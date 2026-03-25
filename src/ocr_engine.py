"""
OCR Engine for RenAIssance Project
Supports both Tesseract and EasyOCR
"""

import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

# Import Tesseract config
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from src.tesseract_config import *
except:
    pass

import pytesseract

class OCREngine:
    def __init__(self, engine="tesseract", language="spa"):
        """
        Initialize OCR engine
        
        Args:
            engine: "tesseract" or "easyocr"
            language: Language code (spa for Spanish)
        """
        self.engine = engine
        self.language = language
        
        if engine == "easyocr":
            import easyocr
            print(f"Loading EasyOCR for {language}...")
            self.reader = easyocr.Reader([language], gpu=False)
            print("EasyOCR loaded!")
        else:
            # Tesseract is already configured
            print(f"Using Tesseract OCR for {language}")
    
    def extract_text_tesseract(self, image_path):
        """
        Extract text using Tesseract
        
        Args:
            image_path: Path to image file
        
        Returns:
            Extracted text as string
        """
        try:
            # Read image
            image = Image.open(image_path)
            
            # Try Spanish first, fall back to English
            try:
                text = pytesseract.image_to_string(image, lang='spa')
            except:
                # If Spanish not available, use English
                print("  (using English - install Spanish for better results)")
                text = pytesseract.image_to_string(image, lang='eng')
            
            return text.strip()
            
        except Exception as e:
            print(f"Error with Tesseract on {image_path}: {e}")
            return ""
    
    def extract_text_easyocr(self, image_path):
        """
        Extract text using EasyOCR
        
        Args:
            image_path: Path to image file
        
        Returns:
            Extracted text as string
        """
        try:
            # EasyOCR returns list of (bbox, text, confidence)
            results = self.reader.readtext(str(image_path))
            
            # Combine all text
            text_lines = [result[1] for result in results]
            text = '\n'.join(text_lines)
            
            return text.strip()
            
        except Exception as e:
            print(f"Error with EasyOCR on {image_path}: {e}")
            return ""
    
    def extract_text(self, image_path):
        """
        Extract text using selected engine
        
        Args:
            image_path: Path to image file
        
        Returns:
            Extracted text as string
        """
        if self.engine == "easyocr":
            return self.extract_text_easyocr(image_path)
        else:
            return self.extract_text_tesseract(image_path)
    
    def process_batch(self, image_paths, output_dir="outputs/ocr"):
        """
        Process multiple images and save results
        
        Args:
            image_paths: List of image paths
            output_dir: Directory to save OCR results
        
        Returns:
            Dictionary mapping image names to extracted text
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = {}
        
        print(f"\nProcessing {len(image_paths)} images with {self.engine}...")
        print("-" * 60)
        
        for i, img_path in enumerate(image_paths, 1):
            img_path = Path(img_path)
            
            print(f"[{i}/{len(image_paths)}] {img_path.name}...", end=" ")
            
            # Extract text
            text = self.extract_text(img_path)
            
            # Save to file
            output_file = output_dir / f"{img_path.stem}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(text)
            
            results[img_path.name] = text
            
            # Show preview
            preview = text[:50].replace('\n', ' ')
            if len(text) > 50:
                preview += "..."
            print(f"✓ ({len(text)} chars) {preview}")
        
        print("-" * 60)
        print(f"✓ Saved {len(results)} OCR results to {output_dir}/")
        
        return results


# Quick test function
if __name__ == "__main__":
    from pathlib import Path
    
    # Get first few images from Buendia
    images_dir = Path("data/images")
    test_images = sorted(images_dir.glob("Buendia*.png"))[:3]
    
    if not test_images:
        print("No images found. Run dataset_handler.py first.")
    else:
        print("=" * 60)
        print("Testing OCR Engine")
        print("=" * 60)
        
        # Test Tesseract
        print("\n1. Testing Tesseract OCR")
        print("=" * 60)
        ocr = OCREngine(engine="tesseract", language="spa")
        results = ocr.process_batch(test_images, output_dir="outputs/ocr_test")
        
        print("\n✓ Test complete! Check outputs/ocr_test/ for results")
