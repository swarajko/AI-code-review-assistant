#!/usr/bin/env python3
"""Train a transparent TF-IDF + logistic-regression baseline on CodeXGLUE."""

import argparse
import json
from pathlib import Path

import numpy as np
from datasets import load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, f1_score, precision_score, recall_score, roc_auc_score

from train_defect_model import remove_cross_split_duplicates


def metrics(labels, probabilities, threshold):
    predictions = (probabilities >= threshold).astype(int)
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "average_precision": float(average_precision_score(labels, probabilities)),
        "roc_auc": float(roc_auc_score(labels, probabilities)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts/tfidf-baseline-metrics.json")
    args = parser.parse_args()
    dataset, removed = remove_cross_split_duplicates(load_dataset("google/code_x_glue_cc_defect_detection"))
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=2, max_features=250_000, sublinear_tf=True)
    train_x = vectorizer.fit_transform(dataset["train"]["func"])
    validation_x = vectorizer.transform(dataset["validation"]["func"])
    test_x = vectorizer.transform(dataset["test"]["func"])
    train_y = np.asarray(dataset["train"]["target"]).astype(int)
    validation_y = np.asarray(dataset["validation"]["target"]).astype(int)
    test_y = np.asarray(dataset["test"]["target"]).astype(int)
    model = LogisticRegression(class_weight="balanced", max_iter=300, solver="liblinear", random_state=42)
    model.fit(train_x, train_y)
    validation_probabilities = model.predict_proba(validation_x)[:, 1]
    threshold = max(np.linspace(0.05, 0.95, 91), key=lambda value: f1_score(validation_y, (validation_probabilities >= value).astype(int), zero_division=0))
    test_metrics = metrics(test_y, model.predict_proba(test_x)[:, 1], threshold)
    report = {"model": "char_tfidf_logistic_regression", "dataset": "google/code_x_glue_cc_defect_detection", "dataset_sizes": {split: len(dataset[split]) for split in dataset}, "removed_duplicate_rows": removed, "selected_threshold": float(threshold), "test_metrics": test_metrics}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
