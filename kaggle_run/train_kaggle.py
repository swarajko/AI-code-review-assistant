"""GPU training job for the resume-ready AI code review defect detector."""

from __future__ import annotations

import hashlib
import inspect
import json
import os
from pathlib import Path

import numpy as np
import torch
from datasets import DatasetDict, load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          Trainer, TrainingArguments, set_seed)

OUT = Path("/kaggle/working/ai_code_review_outputs")
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42
MODEL_NAME = "microsoft/codebert-base"
DATASET_NAME = "google/code_x_glue_cc_defect_detection"
MAX_LENGTH = 256


def normalize(code):
    return " ".join(code.split())


def digest(code):
    return hashlib.sha256(normalize(code).encode()).hexdigest()


def clean_splits(dataset):
    """Keep the official test rows fixed and remove duplicates from train/dev."""
    test_hashes = {digest(row["func"]) for row in dataset["test"]}
    val_hashes, val_keep = set(), []
    for i, row in enumerate(dataset["validation"]):
        h = digest(row["func"])
        if h not in test_hashes and h not in val_hashes:
            val_hashes.add(h); val_keep.append(i)
    occupied = test_hashes | val_hashes
    train_hashes, train_keep = set(), []
    for i, row in enumerate(dataset["train"]):
        h = digest(row["func"])
        if h not in occupied and h not in train_hashes:
            train_hashes.add(h); train_keep.append(i)
    cleaned = DatasetDict({
        "train": dataset["train"].select(train_keep),
        "validation": dataset["validation"].select(val_keep),
        "test": dataset["test"],
    })
    return cleaned, {"train": len(dataset["train"]) - len(train_keep), "validation": len(dataset["validation"]) - len(val_keep)}


def scores(labels, probabilities, threshold):
    predictions = (probabilities >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(labels, predictions, labels=[0, 1]).ravel()
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "average_precision": float(average_precision_score(labels, probabilities)),
        "roc_auc": float(roc_auc_score(labels, probabilities)),
        "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]],
        "threshold": float(threshold),
    }


def best_threshold(labels, probabilities):
    return max(np.linspace(0.05, 0.95, 181), key=lambda t: f1_score(labels, probabilities >= t, zero_division=0))


class WeightedTrainer(Trainer):
    def __init__(self, class_weights, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.class_weights = class_weights

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs.pop("labels").long()
        outputs = model(**inputs)
        loss = torch.nn.functional.cross_entropy(outputs.logits, labels, weight=self.class_weights.to(outputs.logits.device))
        return (loss, outputs) if return_outputs else loss


def main():
    set_seed(SEED)
    dataset, removed = clean_splits(load_dataset(DATASET_NAME))
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    def tokenize(batch):
        return tokenizer(batch["func"], truncation=True, max_length=MAX_LENGTH)

    tokenized = dataset.map(tokenize, batched=True, remove_columns=["func", "project", "commit_id", "id"])
    tokenized = tokenized.rename_column("target", "labels")
    # Leave examples as Python lists. Trainer's data collator converts them to
    # tensors and this avoids an incompatible torchvision formatter on some
    # hosted runtimes.

    # Transparent non-neural baseline on exactly the same cleaned split.
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=2, max_features=250_000, sublinear_tf=True)
    bx = vectorizer.fit_transform(dataset["train"]["func"])
    bv = vectorizer.transform(dataset["validation"]["func"])
    bt = vectorizer.transform(dataset["test"]["func"])
    by = np.asarray(dataset["train"]["target"]).astype(int)
    vy = np.asarray(dataset["validation"]["target"]).astype(int)
    ty = np.asarray(dataset["test"]["target"]).astype(int)
    baseline = LogisticRegression(class_weight="balanced", max_iter=300, solver="liblinear", random_state=SEED)
    baseline.fit(bx, by)
    bpv = baseline.predict_proba(bv)[:, 1]
    bpt = baseline.predict_proba(bt)[:, 1]
    bt_threshold = best_threshold(vy, bpv)
    (OUT / "baseline_metrics.json").write_text(json.dumps(scores(ty, bpt, bt_threshold), indent=2))

    labels = by
    counts = np.bincount(labels, minlength=2).astype(float)
    weights = torch.tensor(counts.sum() / (2 * np.maximum(counts, 1)), dtype=torch.float32)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2)
    def compute_metrics(pred):
        logits, labels = pred
        probabilities = torch.softmax(torch.tensor(logits), dim=-1).numpy()[:, 1]
        return scores(labels.astype(int), probabilities, 0.5)

    args_kwargs = dict(
        output_dir=str(OUT / "checkpoints"), learning_rate=2e-5, num_train_epochs=3,
        per_device_train_batch_size=16, per_device_eval_batch_size=32,
        gradient_accumulation_steps=1, save_strategy="epoch", load_best_model_at_end=True,
        metric_for_best_model="f1", greater_is_better=True, logging_steps=100,
        save_total_limit=2, report_to="none", fp16=torch.cuda.is_available(), seed=SEED,
        dataloader_num_workers=2, warmup_ratio=0.1, weight_decay=0.01,
    )
    ta_params = inspect.signature(TrainingArguments.__init__).parameters
    args_kwargs["eval_strategy" if "eval_strategy" in ta_params else "evaluation_strategy"] = "epoch"
    training_args = TrainingArguments(**args_kwargs)
    trainer_kwargs = dict(model=model, args=training_args, train_dataset=tokenized["train"],
                          eval_dataset=tokenized["validation"], compute_metrics=compute_metrics)
    trainer_params = inspect.signature(Trainer.__init__).parameters
    trainer_kwargs["processing_class" if "processing_class" in trainer_params else "tokenizer"] = tokenizer
    trainer = WeightedTrainer(class_weights=weights, **trainer_kwargs)
    trainer.train()
    trainer.save_model(str(OUT / "codebert-model"))
    tokenizer.save_pretrained(str(OUT / "codebert-model"))

    vp = trainer.predict(tokenized["validation"])
    tp = trainer.predict(tokenized["test"])
    validation_probabilities = torch.softmax(torch.tensor(vp.predictions), dim=-1).numpy()[:, 1]
    test_probabilities = torch.softmax(torch.tensor(tp.predictions), dim=-1).numpy()[:, 1]
    threshold = best_threshold(vy, validation_probabilities)
    report = {
        "dataset": DATASET_NAME, "model": MODEL_NAME, "seed": SEED,
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "dataset_sizes": {key: len(dataset[key]) for key in dataset},
        "removed_duplicate_rows": removed, "max_length": MAX_LENGTH,
        "class_counts": {str(i): int(v) for i, v in enumerate(counts)},
        "selected_threshold_from_validation": float(threshold),
        "baseline_test_metrics": scores(ty, bpt, bt_threshold),
        "codebert_test_metrics": scores(ty, test_probabilities, threshold),
    }
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2))
    rows = [{"index": i, "label": int(label), "probability": float(probability), "prediction": int(probability >= threshold)} for i, (label, probability) in enumerate(zip(ty, test_probabilities))]
    (OUT / "test_predictions.json").write_text(json.dumps(rows))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
