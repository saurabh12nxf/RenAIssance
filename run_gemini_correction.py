"""
STEP 4: LLM Correction with Gemini
Fast, cloud-based OCR correction
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.llm_corrector_gemini import GeminiCorrector

def run_gemini_correction(num_pages=5):
    """
    Run Gemini correction on OCR results
    
    Args:
        num_pages: Number of pages to process
    """
    
    # Check for API key
    api_key = os.getenv('GOOGLE_API_KEY')
    
    if not api_key:
        print("=" * 60)
        print("Google API Key Required")
        print("=" * 60)
        print("\nQuick Setup:")
        print("1. Get free API key: https://makersuite.google.com/app/apikey")
        print("2. Run: set GOOGLE_API_KEY=your-key-here")
        print("3. Run this script again")
        print("=" * 60)
        return
    
    print("=" * 60)
    print("STEP 4: Gemini-Based OCR Correction")
    print("=" * 60)
    
    # Load OCR results
    ocr_dir = Path("outputs/baseline_ocr")
    ocr_files = sorted(ocr_dir.glob("Buendia*.txt"))[:num_pages]
    
    if not ocr_files:
        print("\n✗ No OCR results found!")
        print("Run: python run_baseline_ocr.py first")
        return
    
    print(f"\nProcessing {len(ocr_files)} OCR results")
    print("=" * 60)
    
    # Load OCR texts
    ocr_results = {}
    for ocr_file in ocr_files:
        with open(ocr_file, 'r', encoding='utf-8') as f:
            ocr_results[ocr_file.name] = f.read()
    
    # Initialize Gemini corrector
    corrector = GeminiCorrector()
    
    # Correct texts
    corrected_results = corrector.correct_batch(ocr_results)
    
    # Show comparison
    print("\n" + "=" * 60)
    print("BEFORE vs AFTER COMPARISON")
    print("=" * 60)
    
    for filename in list(ocr_results.keys())[:2]:  # Show first 2
        print(f"\n{filename}")
        print("-" * 60)
        
        ocr_text = ocr_results[filename]
        corrected_text = corrected_results[filename]
        
        print("BEFORE (OCR):")
        print(ocr_text[:300])
        
        print("\n\nAFTER (Gemini):")
        print(corrected_text[:300])
        
        print("\n" + "-" * 60)
    
    print("\n" + "=" * 60)
    print("SUCCESS!")
    print("=" * 60)
    print("\n✓ Corrected texts saved to: outputs/llm_corrected/")
    print("\nNext: Calculate accuracy metrics (CER/WER)")
    print("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run Gemini correction")
    parser.add_argument("--pages", type=int, default=5, help="Number of pages to process")
    
    args = parser.parse_args()
    
    run_gemini_correction(num_pages=args.pages)
