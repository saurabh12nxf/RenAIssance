"""
Convert Remaining PDFs (Optional)
Run this later when you want to process the other documents
You can do them one at a time to avoid overheating
"""

import sys
from pathlib import Path

# Add to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.dataset_handler import DatasetHandler

def convert_one_pdf(pdf_name, dpi=200):
    """
    Convert a single PDF to images
    
    Args:
        pdf_name: Name of the PDF file (e.g., "Covarrubias - Tesoro lengua.pdf")
        dpi: Resolution (200 is faster and cooler than 300)
    """
    handler = DatasetHandler()
    
    pdf_path = Path("data/raw") / pdf_name
    
    if not pdf_path.exists():
        print(f"Error: {pdf_name} not found in data/raw/")
        return
    
    print("=" * 60)
    print(f"Converting: {pdf_name}")
    print(f"DPI: {dpi} (lower = faster, less heat)")
    print("=" * 60)
    print("\nTip: You can stop anytime with Ctrl+C")
    print("Already converted pages will be saved.\n")
    
    handler.pdf_to_images(pdf_path, dpi=dpi)

def list_remaining():
    """Show which PDFs haven't been converted yet"""
    
    raw_dir = Path("data/raw")
    images_dir = Path("data/images")
    
    all_pdfs = sorted(raw_dir.glob("*.pdf"))
    
    print("=" * 60)
    print("PDF Conversion Status")
    print("=" * 60)
    
    for pdf in all_pdfs:
        # Check if images exist for this PDF
        pattern = f"{pdf.stem}_page*.png"
        images = list(images_dir.glob(pattern))
        
        if images:
            print(f"✓ {pdf.name} ({len(images)} pages)")
        else:
            size_mb = pdf.stat().st_size / (1024 * 1024)
            print(f"  {pdf.name} ({size_mb:.1f} MB) - NOT CONVERTED")
    
    print("\n" + "=" * 60)
    print("To convert a specific PDF:")
    print("  python convert_remaining.py <filename>")
    print("\nExample:")
    print('  python convert_remaining.py "PORCONES.23.5 - 1628.pdf"')
    print("\nOr convert all remaining:")
    print("  python convert_remaining.py all")
    print("=" * 60)

def convert_all_remaining(dpi=200):
    """Convert all PDFs that haven't been converted yet"""
    
    raw_dir = Path("data/raw")
    images_dir = Path("data/images")
    
    all_pdfs = sorted(raw_dir.glob("*.pdf"))
    remaining = []
    
    for pdf in all_pdfs:
        pattern = f"{pdf.stem}_page*.png"
        images = list(images_dir.glob(pattern))
        if not images:
            remaining.append(pdf)
    
    if not remaining:
        print("All PDFs have been converted!")
        return
    
    print("=" * 60)
    print(f"Converting {len(remaining)} remaining PDFs")
    print(f"DPI: {dpi}")
    print("=" * 60)
    print("\nThis will take time. You can:")
    print("  - Let it run overnight")
    print("  - Stop anytime with Ctrl+C")
    print("  - Convert one at a time instead")
    print("\n" + "=" * 60)
    
    input("Press Enter to continue or Ctrl+C to cancel...")
    
    handler = DatasetHandler()
    
    for i, pdf in enumerate(remaining, 1):
        print(f"\n[{i}/{len(remaining)}] Processing {pdf.name}...")
        try:
            handler.pdf_to_images(pdf, dpi=dpi)
        except KeyboardInterrupt:
            print("\n\nStopped by user. Progress saved!")
            break
        except Exception as e:
            print(f"Error: {e}")
            continue

if __name__ == "__main__":
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        if arg.lower() == "all":
            convert_all_remaining(dpi=200)
        else:
            # Convert specific PDF
            convert_one_pdf(arg, dpi=200)
    else:
        # Show status
        list_remaining()
