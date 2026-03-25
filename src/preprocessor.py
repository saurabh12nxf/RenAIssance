"""
Image Preprocessing for OCR
Improves image quality before OCR extraction
"""

import cv2
import numpy as np
from PIL import Image
from pathlib import Path

class ImagePreprocessor:
    def __init__(self):
        """Initialize preprocessor"""
        pass
    
    def grayscale(self, image):
        """Convert image to grayscale"""
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def remove_noise(self, image):
        """Remove noise using median blur"""
        return cv2.medianBlur(image, 3)
    
    def threshold(self, image):
        """
        Apply adaptive thresholding for better text extraction
        Works better than simple thresholding for varying lighting
        """
        return cv2.adaptiveThreshold(
            image, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
    
    def dilate(self, image):
        """Dilate text to make it thicker (helps with thin fonts)"""
        kernel = np.ones((2, 2), np.uint8)
        return cv2.dilate(image, kernel, iterations=1)
    
    def erode(self, image):
        """Erode to remove small noise"""
        kernel = np.ones((2, 2), np.uint8)
        return cv2.erode(image, kernel, iterations=1)
    
    def enhance_contrast(self, image):
        """Enhance contrast using CLAHE"""
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(image)
    
    def preprocess_basic(self, image_path):
        """
        Basic preprocessing pipeline
        
        Args:
            image_path: Path to input image
        
        Returns:
            Preprocessed image (numpy array)
        """
        # Read image
        img = cv2.imread(str(image_path))
        
        # Convert to grayscale
        gray = self.grayscale(img)
        
        # Remove noise
        denoised = self.remove_noise(gray)
        
        # Apply thresholding
        thresh = self.threshold(denoised)
        
        return thresh
    
    def preprocess_advanced(self, image_path):
        """
        Advanced preprocessing with contrast enhancement
        
        Args:
            image_path: Path to input image
        
        Returns:
            Preprocessed image (numpy array)
        """
        # Read image
        img = cv2.imread(str(image_path))
        
        # Convert to grayscale
        gray = self.grayscale(img)
        
        # Enhance contrast first
        enhanced = self.enhance_contrast(gray)
        
        # Remove noise
        denoised = self.remove_noise(enhanced)
        
        # Apply thresholding
        thresh = self.threshold(denoised)
        
        # Light erosion to clean up
        cleaned = self.erode(thresh)
        
        return cleaned
    
    def save_comparison(self, original_path, output_dir="data/processed"):
        """
        Save original and preprocessed versions for comparison
        
        Args:
            original_path: Path to original image
            output_dir: Directory to save processed images
        
        Returns:
            Paths to saved images
        """
        original_path = Path(original_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Read original
        original = cv2.imread(str(original_path))
        
        # Process with both methods
        basic = self.preprocess_basic(original_path)
        advanced = self.preprocess_advanced(original_path)
        
        # Save all versions
        base_name = original_path.stem
        
        original_out = output_dir / f"{base_name}_original.png"
        basic_out = output_dir / f"{base_name}_basic.png"
        advanced_out = output_dir / f"{base_name}_advanced.png"
        
        cv2.imwrite(str(original_out), original)
        cv2.imwrite(str(basic_out), basic)
        cv2.imwrite(str(advanced_out), advanced)
        
        return {
            'original': original_out,
            'basic': basic_out,
            'advanced': advanced_out
        }
    
    def process_batch(self, image_paths, output_dir="data/processed", method="advanced"):
        """
        Process multiple images
        
        Args:
            image_paths: List of image paths
            output_dir: Directory to save processed images
            method: "basic" or "advanced"
        
        Returns:
            List of processed image paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        processed_paths = []
        
        print(f"\nPreprocessing {len(image_paths)} images ({method} method)...")
        print("-" * 60)
        
        for i, img_path in enumerate(image_paths, 1):
            img_path = Path(img_path)
            
            print(f"[{i}/{len(image_paths)}] {img_path.name}...", end=" ")
            
            # Preprocess
            if method == "advanced":
                processed = self.preprocess_advanced(img_path)
            else:
                processed = self.preprocess_basic(img_path)
            
            # Save
            output_path = output_dir / img_path.name
            cv2.imwrite(str(output_path), processed)
            processed_paths.append(output_path)
            
            print("✓")
        
        print("-" * 60)
        print(f"✓ Saved {len(processed_paths)} processed images to {output_dir}/")
        
        return processed_paths


# Test function
if __name__ == "__main__":
    from pathlib import Path
    
    # Get first image from Buendia
    images_dir = Path("data/images")
    test_image = list(images_dir.glob("Buendia*.png"))[0]
    
    if test_image:
        print("=" * 60)
        print("Testing Image Preprocessing")
        print("=" * 60)
        
        preprocessor = ImagePreprocessor()
        
        print(f"\nProcessing: {test_image.name}")
        results = preprocessor.save_comparison(test_image)
        
        print("\n✓ Saved comparison images:")
        for version, path in results.items():
            print(f"  - {version}: {path}")
        
        print("\n" + "=" * 60)
        print("Check data/processed/ to compare versions!")
        print("=" * 60)
    else:
        print("No images found. Run dataset_handler.py first.")
