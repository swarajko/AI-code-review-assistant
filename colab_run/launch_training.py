"""Colab launcher: install runtime dependencies and execute the shared GPU job."""

import subprocess
import sys
from pathlib import Path

subprocess.run([
    sys.executable, "-m", "pip", "install", "-q",
    "datasets>=2.18,<4", "transformers>=4.35,<5", "accelerate>=0.27",
    "scikit-learn>=1.3",
], check=True)

source = Path("/content/train_kaggle.py").read_text(encoding="utf-8")
source = source.replace("/kaggle/working/ai_code_review_outputs", "/content/ai_code_review_outputs")
exec(compile(source, "/content/train_colab.py", "exec"), {"__name__": "__main__"})
