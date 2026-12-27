#!/usr/bin/env python3
"""Fine-tune a code encoder on CodeXGLUE defect detection.

This script intentionally keeps the official train/validation/test split. It
also checks normalized source hashes across splits so duplicated functions do
not inflate the reported test score.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
from pathlib import Path
from typing import Any, Dict

import numpy as np
import torch
from datasets import DatasetDict, load_dataset
from sklearn.metrics import accuracy_score, average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          Trainer, TrainingArguments, set_seed)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-name", default="microsoft/codebert-base")
    parser.add_argument("--output-dir", default="artifacts/codebert-defect")
    parser.add_argument("--dataset-name", default="google/code_x_glue_cc_defect_detection")
    parser.add_argument("--max-length", type=int, default=256)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--train-samples", type=int, default=None, help="Optional reproducible cap; default uses all 21,854 examples")
    parser.add_argument("--validation-samples", type=int, default=None)
    parser.add_argument("--test-samples", type=int, default=None, help="Optional cap for pipeline smoke tests; omit for the full official test set")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--gradient-accumulation", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    return parser.parse_args()


def normalize_code(code: str) -> str:
    return " ".join(code.split())


def leakage_report(dataset: DatasetDict) -> Dict[str, int]:
    hashes = {
        split: {hashlib.sha256(normalize_code(row["func"]).encode()).hexdigest() for row in dataset[split]}
        for split in ("train", "validation", "test")
    }
    return {
        "train_validation_overlap": len(hashes["train"] & hashes["validation"]),
        "train_test_overlap": len(hashes["train"] & hashes["test"]),
        "validation_test_overlap": len(hashes["validation"] & hashes["test"]),
    }


def remove_cross_split_duplicates(dataset: DatasetDict) -> tuple[DatasetDict, Dict[str, int]]:
    """Keep test rows fixed and remove their duplicates from train/validation."""
    test_hashes = {hashlib.sha256(normalize_code(row["func"]).encode()).hexdigest() for row in dataset["test"]}
    validation_hashes = set()
    validation_keep = []
    removed = {"train": 0, "validation": 0}
    for index, row in enumerate(dataset["validation"]):
        digest = hashlib.sha256(normalize_code(row["func"]).encode()).hexdigest()
        if digest in test_hashes or digest in validation_hashes:
            removed["validation"] += 1
        else:
            validation_hashes.add(digest)
            validation_keep.append(index)

    train_keep = []
    occupied = test_hashes | validation_hashes
    train_hashes = set()
    for index, row in enumerate(dataset["train"]):
        digest = hashlib.sha256(normalize_code(row["func"]).encode()).hexdigest()
        if digest in occupied or digest in train_hashes:
            removed["train"] += 1
        else:
            train_hashes.add(digest)
            train_keep.append(index)
    cleaned = DatasetDict({
        "train": dataset["train"].select(train_keep),
        "validation": dataset["validation"].select(validation_keep),
        "test": dataset["test"],
    })
    return cleaned, removed


def probabilities_from_logits(logits: np.ndarray) -> np.ndarray:
    return torch.softmax(torch.tensor(logits), dim=-1).numpy()[:, 1]


def metrics_from_logits(logits: np.ndarray, labels: np.ndarray, threshold: float = 0.5) -> Dict[str, float]:
    probabilities = probabilities_from_logits(logits)
    predictions = (probabilities >= threshold).astype(int)
    result = {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "average_precision": float(average_precision_score(labels, probabilities)),
    }
    if len(np.unique(labels)) == 2:
        result["roc_auc"] = float(roc_auc_score(labels, probabilities))
    return result


class WeightedTrainer(Trainer):
    """Trainer with inverse-frequency class weights for the imbalanced data."""

    def __init__(self, class_weights: torch.Tensor, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.class_weights = class_weights

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs.pop("labels").long()
        outputs = model(**inputs)
        weights = self.class_weights.to(outputs.logits.device)
        loss = torch.nn.functional.cross_entropy(outputs.logits, labels, weight=weights)
        return (loss, outputs) if return_outputs else loss


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    random.seed(args.seed)
    np.random.seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    dataset = load_dataset(args.dataset_name)
    original_leakage = leakage_report(dataset)
    dataset, removed_duplicates = remove_cross_split_duplicates(dataset)
    leakage = leakage_report(dataset)
    if any(leakage.values()):
        raise RuntimeError(f"Duplicate leakage remains after cleaning: {leakage}")

    if args.train_samples:
        dataset["train"] = dataset["train"].shuffle(seed=args.seed).select(range(min(args.train_samples, len(dataset["train"]))))
    if args.validation_samples:
        dataset["validation"] = dataset["validation"].select(range(min(args.validation_samples, len(dataset["validation"]))))
    if args.test_samples:
        dataset["test"] = dataset["test"].select(range(min(args.test_samples, len(dataset["test"]))))

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    def tokenize(batch):
        return tokenizer(batch["func"], truncation=True, max_length=args.max_length)

    tokenized = dataset.map(tokenize, batched=True, remove_columns=["func", "project", "commit_id", "id"])
    tokenized = tokenized.rename_column("target", "labels")
    model = AutoModelForSequenceClassification.from_pretrained(args.model_name, num_labels=2)

    labels = np.asarray(tokenized["train"]["labels"])
    counts = np.bincount(labels, minlength=2).astype(float)
    class_weights = torch.tensor(counts.sum() / (2 * np.maximum(counts, 1)), dtype=torch.float32)

    def compute_metrics(eval_prediction):
        logits, labels = eval_prediction
        return metrics_from_logits(logits, labels)

    training_args = TrainingArguments(
        output_dir=str(output_dir),
        learning_rate=args.learning_rate,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        greater_is_better=True,
        logging_steps=50,
        save_total_limit=2,
        report_to="none",
        dataloader_num_workers=0,
        fp16=torch.cuda.is_available(),
        seed=args.seed,
    )
    trainer = WeightedTrainer(
        class_weights=class_weights,
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["validation"],
        processing_class=tokenizer,
        compute_metrics=compute_metrics,
    )
    trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    validation_predictions = trainer.predict(tokenized["validation"])
    validation_labels = np.asarray(tokenized["validation"]["labels"]).astype(int)
    best_threshold = max(
        np.linspace(0.05, 0.95, 91),
        key=lambda threshold: f1_score(
            validation_labels,
            (probabilities_from_logits(validation_predictions.predictions) >= threshold).astype(int),
            zero_division=0,
        ),
    )
    predictions = trainer.predict(tokenized["test"])
    test_metrics = metrics_from_logits(
        predictions.predictions,
        np.asarray(tokenized["test"]["labels"]).astype(int),
        threshold=float(best_threshold),
    )
    report = {
        "dataset": args.dataset_name,
        "model": args.model_name,
        "seed": args.seed,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "dataset_sizes": {split: len(dataset[split]) for split in dataset},
        "max_length": args.max_length,
        "class_counts": {str(i): int(count) for i, count in enumerate(counts)},
        "class_weights": class_weights.tolist(),
        "leakage": leakage,
        "original_official_split_leakage": original_leakage,
        "removed_duplicate_rows": removed_duplicates,
        "test_metrics": test_metrics,
        "selected_threshold": float(best_threshold),
    }
    (output_dir / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
