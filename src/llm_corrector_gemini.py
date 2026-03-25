"""
LLM-based OCR Correction using Google Gemini
Fast, cloud-based correction for OCR errors
"""

from google import genai
from google.genai import types
from pathlib import Path
import time
import os

class GeminiCorrector:
    def __init__(self, api_key=None, model="models/gemini-2.5-flash"):
        """
        Initialize Gemini corrector
        
        Args:
            api_key: Google API key (or set GOOGLE_API_KEY env variable)
            model: Gemini model to use
        """
        self.model_name = model
        
        # Get API key
        if not api_key:
            api_key = os.getenv('GOOGLE_API_KEY')
        
        if not api_key:
            raise ValueError("API key required. Set GOOGLE_API_KEY environment variable.")
        
        try:
            self.client = genai.Client(api_key=api_key)
            print(f"✓ Initialized Gemini model: {model}")
        except Exception as e:
            print(f"✗ Error initializing Gemini: {e}")
            raise
    
    def create_correction_prompt(self, ocr_text):
        """
        Create a prompt for OCR correction
        
        Args:
            ocr_text: Raw OCR output with errors
        
        Returns:
            Formatted prompt for LLM
        """
        prompt = f"""You are correcting OCR errors in an early modern Spanish text (16th-18th century).

RULES:
1. Fix spacing errors and broken words
2. Remove random symbols (€, %, _, etc.)
3. Fix obvious character misreads
4. KEEP historical spellings (Nueftra, Chrifto, Iefus, etc.)
5. KEEP old typography (f for s in middle of words)
6. Do NOT modernize the language
7. Output ONLY the corrected text, no explanations

OCR TEXT:
{ocr_text}

CORRECTED TEXT:"""
        
        return prompt
    
    def correct_text(self, ocr_text):
        """
        Correct OCR text using Gemini
        
        Args:
            ocr_text: Raw OCR output
        
        Returns:
            Corrected text
        """
        if not ocr_text.strip():
            return ""
        
        try:
            prompt = self.create_correction_prompt(ocr_text)
            
            # Generate correction
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=2000,
                )
            )
            
            corrected = response.text.strip()
            return corrected
            
        except Exception as e:
            print(f"Error: {e}")
            return ocr_text
    
    def correct_batch(self, ocr_results, output_dir="outputs/llm_corrected", delay=1):
        """
        Correct multiple OCR results
        
        Args:
            ocr_results: Dictionary mapping filenames to OCR text
            output_dir: Directory to save corrected results
            delay: Seconds to wait between requests (rate limiting)
        
        Returns:
            Dictionary mapping filenames to corrected text
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        corrected_results = {}
        
        print(f"\nCorrecting {len(ocr_results)} texts with Gemini...")
        print("-" * 60)
        
        for i, (filename, ocr_text) in enumerate(ocr_results.items(), 1):
            print(f"[{i}/{len(ocr_results)}] {filename}...", end=" ")
            
            # Correct text
            corrected = self.correct_text(ocr_text)
            
            # Save to file
            output_file = output_dir / filename.replace('.png', '.txt')
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(corrected)
            
            corrected_results[filename] = corrected
            
            # Show preview
            preview = corrected[:50].replace('\n', ' ')
            if len(corrected) > 50:
                preview += "..."
            print(f"✓ {preview}")
            
            # Rate limiting
            if i < len(ocr_results):
                time.sleep(delay)
        
        print("-" * 60)
        print(f"✓ Saved {len(corrected_results)} corrected texts to {output_dir}/")
        
        return corrected_results


# Test function
if __name__ == "__main__":
    import os
    
    # Check for API key
    api_key = os.getenv('GOOGLE_API_KEY')
    
    if not api_key:
        print("=" * 60)
        print("Google API Key Required")
        print("=" * 60)
        print("\n1. Get your free API key:")
        print("   https://makersuite.google.com/app/apikey")
        print("\n2. Set it as environment variable:")
        print("   Windows: set GOOGLE_API_KEY=your-key-here")
        print("   Linux/Mac: export GOOGLE_API_KEY=your-key-here")
        print("\n3. Run this script again")
        print("=" * 60)
    else:
        # Test with a sample
        sample_ocr = """e Exit — Insitrucc ión de christiana y política cortesania con Dios y con los hombres — Fausto Agustín de Buendia _
= T Q O AM

.. | % INSTRUCCION €
CHRISTIANA , Y POLITICA"""
        
        print("=" * 60)
        print("Testing Gemini Correction")
        print("=" * 60)
        
        corrector = GeminiCorrector()
        
        print("\nOriginal OCR:")
        print("-" * 60)
        print(sample_ocr)
        
        print("\n\nCorrecting with Gemini...")
        print("-" * 60)
        
        corrected = corrector.correct_text(sample_ocr)
        
        print("\nCorrected Text:")
        print("-" * 60)
        print(corrected)
        
        print("\n" + "=" * 60)
        print("✓ Test complete!")
        print("=" * 60)
