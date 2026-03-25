# Setup Guide - RenAIssance OCR Project

## Prerequisites

### 1. Python Environment
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. System Dependencies

#### Tesseract OCR
**Windows:**
- Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
- Install and add to PATH
- Verify: `tesseract --version`

**Linux:**
```bash
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-spa  # Spanish language pack
```

**Mac:**
```bash
brew install tesseract
brew install tesseract-lang  # For Spanish support
```

#### Poppler (for PDF conversion)
**Windows:**
- Download from: https://github.com/oschwartz10612/poppler-windows/releases
- Extract and add `bin` folder to PATH

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**Mac:**
```bash
brew install poppler
```

### 4. Ollama (for LLM integration)
- Download from: https://ollama.ai/download
- Install and run: `ollama serve`
- Pull a model: `ollama pull llama2` or `ollama pull mistral`

## Dataset Setup

1. Place your PDF files in `data/raw/`
2. Place corresponding ground truth text files in `data/ground_truth/`
   - Naming convention: `filename_page001.txt` for `filename_page001.png`

## Quick Start

```bash
# Test dataset handler
python src/dataset_handler.py

# This will:
# - Convert PDFs to images
# - Check ground truth alignment
# - Create image_mapping.json
```

## Troubleshooting

### PDF conversion fails
- Make sure poppler is installed and in PATH
- Try lower DPI (200 instead of 300)

### Tesseract not found
- Verify installation: `tesseract --version`
- On Windows, add to PATH manually

### Ollama connection error
- Make sure Ollama is running: `ollama serve`
- Check if model is downloaded: `ollama list`

## Next Steps

After setup, proceed to the Jupyter notebook in `notebooks/` to start the OCR pipeline.
