# AI Code Review Assistant

An intelligent, AI-powered code review system that automatically analyzes code for bugs, security vulnerabilities, quality issues, and best practices using advanced NLP models.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Transformers](https://img.shields.io/badge/Transformers-4.35+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

### AI-Powered Analysis
- **Bug Detection**: AST-backed and pattern-based checks identify potential bugs with precise line numbers
- **Security Scanning**: Detects security vulnerabilities and unsafe coding practices
- **Code Quality Metrics**: Calculates complexity, maintainability, and quality scores
- **Style Checking**: Enforces coding standards and best practices

### Multi-Language Support
- Python, JavaScript, Java, C++, C#, TypeScript
- Automatic language detection
- Language-specific analysis rules

### Comprehensive Reporting
- Interactive web dashboard with visualizations
- Detailed issue categorization and severity levels
- Actionable recommendations for code improvement
- Real-time analysis with 2-5 second response times

### Modern Architecture
- RESTful API with FastAPI
- Streamlit web interface
- Docker containerization
- Production-ready deployment

## Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ai-code-review-assistant.git
cd ai-code-review-assistant
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
# Web interface
python -m streamlit run app.py --server.port=8501

# API server
python -m uvicorn api:app --host 0.0.0.0 --port 8000

# Or use the run script
python run.py web
```

4. **Access the application**
- Web Interface: http://localhost:8501
- API Documentation: http://localhost:8000/docs

## Usage

### Web Interface

1. **Upload Code**: Choose from file upload, paste code, or GitHub URL
2. **Select Analysis**: Choose analysis types (Bug Detection, Security Scan, etc.)
3. **Configure Options**: Set language and severity filters
4. **Analyze**: Click "Analyze Code" to get comprehensive results
5. **Review Results**: View detailed analysis with visualizations and recommendations

### API Usage

#### Analyze Code
```python
import requests

response = requests.post("http://localhost:8000/analyze", json={
    "code": "def hello():\n    print('Hello World')",
    "filename": "hello.py",
    "analysis_types": ["Bug Detection", "Security Scan"],
    "language": "Python"
})

results = response.json()
print(f"Quality Score: {results['quality_score']}")
print(f"Issues Found: {len(results['issues'])}")
```

#### Upload File
```python
with open("your_code.py", "rb") as f:
    response = requests.post(
        "http://localhost:8000/analyze-file",
        files={"file": f},
        data={"analysis_types": "Bug Detection,Security Scan,Code Quality"}
    )
```

## Analysis Types

### Bug Detection
- Pattern-based bug detection
- AI-powered analysis using CodeBERT
- Common programming mistakes
- Logic errors and edge cases

### Security Scan
- SQL injection vulnerabilities
- Code injection risks (eval, exec)
- Hardcoded credentials detection
- Unsafe deserialization
- Command injection vulnerabilities

### Code Quality
- Cyclomatic complexity analysis
- Maintainability index calculation
- Code duplication detection
- Function and class metrics
- Comment density analysis

### Style Check
- Line length violations
- Indentation consistency
- Naming convention compliance
- Code formatting standards

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │   REST API      │    │   AI Models     │
│   (Streamlit)   │◄──►│   (FastAPI)     │◄──►│   (CodeBERT)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   File Upload   │    │   Code Analysis │    │   Pattern       │
│   & Management  │    │   Engine        │    │   Matching      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Docker Deployment

### Build and Run
```bash
# Build the Docker image
docker build -t ai-code-reviewer .

# Run the container
docker run -p 8501:8501 -p 8000:8000 ai-code-reviewer
```

### Docker Compose
```bash
docker-compose up -d
```

## Performance Metrics

The repository now includes a deterministic, self-contained benchmark in
`evaluation.py`. It contains 11 labelled security, bug, style, quality, and
syntax cases and reports issue-level precision, recall, F1, and case accuracy.
Run it with:

```bash
python evaluate.py
python evaluate.py --json
```

The current benchmark result is **precision 1.000, recall 1.000, F1 1.000,
case accuracy 1.000**. These are benchmark results on the included regression
cases, not a claim of general-world model accuracy.

### ML training and external evaluation

For learned defect detection, the project uses the public CodeXGLUE defect
detection dataset (21,854 train, 2,732 validation, 2,732 test functions). The
training pipeline removes exact normalized duplicates from train/validation,
keeps the official test split fixed, uses class-weighted cross-entropy, selects
the decision threshold on validation only, and reports accuracy, precision,
recall, F1, ROC-AUC, average precision, and the confusion matrix. A character
TF-IDF/logistic-regression baseline is trained on the same cleaned split.

Local training:

```bash
python baseline_defect_model.py
python train_defect_model.py --model-name microsoft/codebert-base
```

The full GPU run is configured in `kaggle_run/`. After authenticating the
Kaggle CLI, push it with `kaggle kernels push -p kaggle_run`, then download
artifacts with `kaggle kernels output swarajk10/ai-code-review-defect-training
-p artifacts/kaggle`. The downloaded `metrics.json` is the source of truth for
resume claims; synthetic regression metrics must not be presented as model
accuracy.

The completed CodeBERT experiment and held-out test results are summarized in
[`ML_EVALUATION.md`](ML_EVALUATION.md).

## Testing

Run the test suite:
```bash
python -m pytest -q
```

The test suite covers the public analysis behavior, stable issue schemas,
invalid/empty Python input, and the evaluation benchmark. The optional model
path is disabled by default because `microsoft/codebert-base` is a base encoder,
not a bug-classification model. To enable a task-trained classifier, set both
`ENABLE_AI_MODEL=true` and `BUG_MODEL_NAME`.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **Microsoft CodeBERT** for the pre-trained code understanding model
- **Hugging Face Transformers** for the NLP framework
- **Streamlit** for the web interface
- **FastAPI** for the REST API framework

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ai-code-review-assistant/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ai-code-review-assistant/discussions)

---

**Built with ❤️ for the developer community**

*Star this repository if you find it helpful!*
