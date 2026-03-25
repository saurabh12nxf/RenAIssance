"""
Baseline OCR - Step 2
Run OCR on sample images to test the system
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from src.ocr_engine import OCREngine

def run_sample_ocr(num_pages=5, document="Buendia"):
    """
    Run OCR on a sample of pages
    
    Args:
        num_pages: Number of pages to process
        document: Which document to sample from
    """
    
    print("=" * 60)
    print("STEP 2: Baseline OCR")
    print("=" * 60)
    
    # Get sample images
    images_dir = Path("data/images")
    pattern = f"{document}*.png"
    all_images = sorted(images_dir.glob(pattern))
    
    if not all_images:
        print(f"No images found for {document}")
        print("Available documents:")
        for pdf_name in ["Buendia", "Covarrubias", "Guardiola", "PORCONES"]:
            imgs = list(images_dir.glob(f"{pdf_name}*.png"))
            if imgs:
                print(f"  - {pdf_name} ({len(imgs)} pages)")
        return
    
    # Take sample
    sample_images = all_images[:num_pages]
    
    print(f"\nDocument: {document}")
    print(f"Total pages available: {len(all_images)}")
    print(f"Processing sample: {num_pages} pages")
    print("=" * 60)
    
    # Run Tesseract OCR
    print("\nRunning Tesseract OCR...")
    ocr = OCREngine(engine="tesseract", language="spa")
    results = ocr.process_batch(sample_images, output_dir="outputs/baseline_ocr")
    
    # Show sample output
    print("\n" + "=" * 60)
    print("SAMPLE OUTPUT")
    print("=" * 60)
    
    first_image = sample_images[0]
    first_text = results[first_image.name]
    
    print(f"\nFile: {first_image.name}")
    print("-" * 60)
    print(first_text[:500])  # First 500 characters
    if len(first_text) > 500:
        print("...")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print(f"\n1. Check outputs/baseline_ocr/ for all OCR results")
    print(f"2. Open a few images and compare with OCR output")
    print(f"3. Note any errors you see (for improvement)")
    print(f"\nTo process more pages:")
    print(f"  python run_baseline_ocr.py --pages 10")
    print(f"\nTo process a different document:")
    print(f'  python run_baseline_ocr.py --document "PORCONES.23.5"')
    print("=" * 60)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run baseline OCR")
    parser.add_argument("--pages", type=int, default=5, help="Number of pages to process")
    parser.add_argument("--document", type=str, default="Buendia", help="Document name")
    
    args = parser.parse_args()
    
    run_sample_ocr(num_pages=args.pages, document=args.document)
