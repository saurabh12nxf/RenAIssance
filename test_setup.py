"""
Quick setup verification script
Run this to check if all dependencies are properly installed
"""

import sys

def check_import(module_name, package_name=None):
    """Try importing a module and report status"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"{package_name}")
        return True
    except ImportError:
        print(f"{package_name} - NOT INSTALLED")
        return False

def check_tesseract():
    """Check if Tesseract is available"""
    try:
        # Try to import our config first
        try:
            import src.tesseract_config
        except:
            pass
        
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"Tesseract OCR (version {version})")
        return True
    except Exception as e:
        print(f"Tesseract OCR - NOT FOUND")
        print(f"  Error: {e}")
        print(f"  Run: python fix_tesseract_path.py")
        return False

def check_ollama():
    """Check if Ollama is running"""
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"Ollama (running with {len(models)} model(s))")
            if models:
                for model in models:
                    print(f"  - {model['name']}")
            return True
        else:
            print(f"Ollama - Server responded with status {response.status_code}")
            return False
    except Exception as e:
        print(f"Ollama - NOT RUNNING")
        print(f"  Start with: ollama serve")
        return False

print("=" * 60)
print("RenAIssance OCR - Setup Verification")
print("=" * 60)

print("\nChecking Python packages...")
print("-" * 60)

packages = [
    ("PIL", "Pillow"),
    ("pdf2image", "pdf2image"),
    ("cv2", "opencv-python"),
    ("numpy", "numpy"),
    ("pytesseract", "pytesseract"),
    ("easyocr", "easyocr"),
    ("jiwer", "jiwer"),
    ("Levenshtein", "python-Levenshtein"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
    ("tqdm", "tqdm"),
]

all_good = True
for module, package in packages:
    result = check_import(module, package)
    if not result:
        all_good = False

print("\nChecking system tools...")
print("-" * 60)

if not check_tesseract():
    all_good = False

print("\nChecking LLM service...")
print("-" * 60)

ollama_ok = check_ollama()

print("\n" + "=" * 60)
if all_good:
    print("All required packages are installed!")
    if not ollama_ok:
        print("Note: Ollama is not running (needed for Step 4)")
        print("      Start with: ollama serve")
else:
    print("Some packages are missing. Install with:")
    print("  pip install -r requirements.txt")

print("=" * 60)
