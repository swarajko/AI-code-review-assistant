# Learned defect detector evaluation

This report records the completed GPU experiment. It uses the public
`google/code_x_glue_cc_defect_detection` dataset, whose task is binary
classification of insecure versus secure C functions.

## Experimental protocol

- Base model: `microsoft/codebert-base`
- Hardware: Tesla T4 (Colab)
- Seed: 42
- Training: 3 epochs, maximum sequence length 256, class-weighted cross-entropy
- Data: 21,854 train / 2,732 validation / 2,732 official test examples
- Leakage control: 76 exact normalized duplicate training rows and 1 validation
  duplicate row were removed; the official test split was kept fixed.
- Threshold: selected on validation only by maximizing F1; the test split was
  evaluated once afterward.
- Baseline: character TF-IDF (3–5 grams) plus class-balanced logistic
  regression, trained and threshold-tuned on the same cleaned split.

## Held-out test results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Avg. precision |
|---|---:|---:|---:|---:|---:|---:|
| TF-IDF + logistic regression | 0.625 | 0.564 | 0.809 | 0.664 | 0.713 | 0.675 |
| Fine-tuned CodeBERT | 0.566 | 0.515 | 0.927 | 0.662 | 0.701 | 0.696 |

The fine-tuned model has substantially higher recall and slightly higher
average precision, while the transparent baseline has slightly better F1,
accuracy, and ROC-AUC on this run. This is the honest result: fine-tuning did
not dominate every metric, but it produced a high-recall detector and a
reproducible model-selection/evaluation pipeline.

## Reproduction

```bash
# GPU run configured for Kaggle/Colab
python train_defect_model.py --model-name microsoft/codebert-base

# use the downloaded checkpoint in the application
$env:ENABLE_AI_MODEL="true"
$env:BUG_MODEL_NAME="artifacts/colab_output/codebert-model-final2"
$env:AI_MODEL_THRESHOLD="0.185"
python -m uvicorn api:app --reload
```

The full artifact report is in `artifacts/colab_output/metrics.json` locally;
the large checkpoint is intentionally excluded from Git history.
