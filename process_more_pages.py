"""
Process more pages to get better evaluation
Process first 10-15 pages with OCR and LLM
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.ocr_engine import OCREngine
from src.llm_corrector_gemini import GeminiCorrector

def process_pages(num_pages=15):
    """
    Process more pages for better evaluation
    
    Args:
        num_pages: Number of pages to process
    """
    
    print("=" * 60)
    print(f"Processing {num_pages} Pages for Evaluation")
    print("=" * 60)
    
    # Get images
    images_dir = Path("data/images")
    images = sorted(images_dir.glob("Buendia*.png"))[:num_pages]
    
    if not images:
        print("No images found!")
        return
    
    print(f"\nFound {len(images)} images to process")
    
    # Step 1: OCR
    print("\n" + "=" * 60)
    print("Step 1: Running OCR")
    print("=" * 60)
    
    ocr = OCREngine(engine="tesseract", language="spa")
    ocr_results = ocr.process_batch(images, output_dir="outputs/baseline_ocr")
    
    # Step 2: LLM Correction
    print("\n" + "=" * 60)
    print("Step 2: Running LLM Correction")
    print("=" * 60)
    
    corrector = GeminiCorrector()
    llm_results = corrector.correct_batch(ocr_results, output_dir="outputs/llm_corrected")
    
    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"\n✓ Processed {len(images)} pages")
    print(f"✓ OCR outputs: outputs/baseline_ocr/")
    print(f"✓ LLM outputs: outputs/llm_corrected/")
    print("\nNext: Run evaluation again")
    print("  python run_evaluation_fixed.py")
    print("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=15, help="Number of pages to process")
    args = parser.parse_args()
    
    process_pages(num_pages=args.pages)
