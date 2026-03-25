"""
Dataset Handler for RenAIssance OCR Project
Converts PDF pages to images and manages ground truth alignment
"""

import os
import sys
from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image
import json

# Try to import Poppler config
POPPLER_PATH = None
USE_LOCAL_POPPLER = False

try:
    # Add current directory to path for import
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from src.poppler_config import POPPLER_PATH as _POPPLER_PATH
    POPPLER_PATH = _POPPLER_PATH
    USE_LOCAL_POPPLER = True
except Exception as e:
    pass

class DatasetHandler:
    def __init__(self, raw_dir="data/raw", images_dir="data/images", 
                 ground_truth_dir="data/ground_truth"):
        """
        Initialize paths for dataset handling
        
        Args:
            raw_dir: Directory containing PDF files
            images_dir: Directory to save extracted images
            ground_truth_dir: Directory containing ground truth text files
        """
        self.raw_dir = Path(raw_dir)
        self.images_dir = Path(images_dir)
        self.ground_truth_dir = Path(ground_truth_dir)
        
        # Create directories if they don't exist
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.ground_truth_dir.mkdir(parents=True, exist_ok=True)
        
    def pdf_to_images(self, pdf_path, dpi=300):
        """
        Convert a PDF file to images
        
        Args:
            pdf_path: Path to PDF file
            dpi: Resolution for image extraction (higher = better quality)
        
        Returns:
            List of saved image paths
        """
        print(f"Converting {pdf_path} to images...")
        
        try:
            # Convert PDF to images with local Poppler
            if USE_LOCAL_POPPLER:
                images = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH)
            else:
                images = convert_from_path(pdf_path, dpi=dpi)
            
            # Get PDF filename without extension
            pdf_name = Path(pdf_path).stem
            
            saved_paths = []
            for i, image in enumerate(images, start=1):
                # Save with naming convention: pdfname_page001.png
                image_path = self.images_dir / f"{pdf_name}_page{i:03d}.png"
                image.save(image_path, "PNG")
                saved_paths.append(image_path)
                print(f"  Saved: {image_path.name}")
            
            print(f"✓ Extracted {len(images)} pages from {pdf_name}")
            return saved_paths
            
        except Exception as e:
            print(f"✗ Error converting {pdf_path}: {e}")
            return []
    
    def process_all_pdfs(self, dpi=300):
        """
        Process all PDFs in the raw directory
        
        Args:
            dpi: Resolution for image extraction
        
        Returns:
            Dictionary mapping PDF names to image paths
        """
        pdf_files = list(self.raw_dir.glob("*.pdf"))
        
        if not pdf_files:
            print(f"⚠ No PDF files found in {self.raw_dir}")
            print("  Please add your PDF dataset to data/raw/")
            return {}
        
        print(f"Found {len(pdf_files)} PDF file(s)")
        print("-" * 50)
        
        results = {}
        for pdf_path in pdf_files:
            image_paths = self.pdf_to_images(pdf_path, dpi=dpi)
            results[pdf_path.stem] = [str(p) for p in image_paths]
        
        # Save mapping to JSON for reference
        mapping_path = self.images_dir / "image_mapping.json"
        with open(mapping_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print("-" * 50)
        print(f"✓ Mapping saved to {mapping_path}")
        
        return results
    
    def verify_ground_truth_alignment(self):
        """
        Check if ground truth files exist for extracted images
        This helps identify missing annotations
        """
        image_files = sorted(self.images_dir.glob("*.png"))
        
        if not image_files:
            print("⚠ No images found. Run process_all_pdfs() first.")
            return
        
        print(f"Checking ground truth alignment for {len(image_files)} images...")
        print("-" * 50)
        
        missing = []
        found = []
        
        for img_path in image_files:
            # Expected ground truth file: same name but .txt extension
            gt_path = self.ground_truth_dir / f"{img_path.stem}.txt"
            
            if gt_path.exists():
                found.append(img_path.name)
            else:
                missing.append(img_path.name)
        
        print(f"✓ Found ground truth: {len(found)}/{len(image_files)}")
        
        if missing:
            print(f"⚠ Missing ground truth for {len(missing)} images:")
            for name in missing[:5]:  # Show first 5
                print(f"  - {name}")
            if len(missing) > 5:
                print(f"  ... and {len(missing) - 5} more")
        
        return {"found": found, "missing": missing}


# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("RenAIssance OCR - Dataset Handler")
    print("=" * 60)
    
    if USE_LOCAL_POPPLER:
        print(f"Using local Poppler at: {POPPLER_PATH}")
    else:
        print("Using system Poppler (must be in PATH)")
    
    print("=" * 60)
    
    handler = DatasetHandler()
    
    # Step 1: Convert PDFs to images
    results = handler.process_all_pdfs(dpi=300)
    
    # Step 2: Verify ground truth alignment
    handler.verify_ground_truth_alignment()
