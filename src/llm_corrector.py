"""
LLM-based OCR Correction
Uses Ollama to fix OCR errors while preserving historical language
"""

import requests
import json
from pathlib import Path

class LLMCorrector:
    def __init__(self, model="llama3", base_url="http://localhost:11434"):
        """
        Initialize LLM corrector
        
        Args:
            model: Ollama model name (llama3, mistral, etc.)
            base_url: Ollama API endpoint
        """
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
        
        # Check if Ollama is running
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                print(f"✓ Connected to Ollama")
                models = response.json().get('models', [])
                model_names = [m['name'] for m in models]
                if model in model_names or f"{model}:latest" in model_names:
                    print(f"✓ Using model: {model}")
                else:
                    print(f"⚠ Model '{model}' not found. Available: {', '.join(model_names)}")
            else:
                print(f"⚠ Ollama responded with status {response.status_code}")
        except Exception as e:
            print(f"⚠ Could not connect to Ollama: {e}")
            print("  Make sure Ollama is running: ollama serve")
    
    def create_correction_prompt(self, ocr_text):
        """
        Create a prompt for OCR correction
        
        Args:
            ocr_text: Raw OCR output with errors
        
        Returns:
            Formatted prompt for LLM
        """
        prompt = f"""Fix OCR errors in this early modern Spanish text. Keep historical spellings.

Rules:
- Fix spacing and broken words
- Remove random symbols (€, %, etc.)
- Keep old spellings like "Nueftra", "Chrifto"
- Only output corrected text

Text:
{ocr_text}

Corrected:"""
        
        return prompt
    
    def correct_text(self, ocr_text, temperature=0.3, max_length=500):
        """
        Correct OCR text using LLM
        
        Args:
            ocr_text: Raw OCR output
            temperature: LLM temperature (lower = more conservative)
            max_length: Maximum characters to process (to avoid timeout)
        
        Returns:
            Corrected text
        """
        if not ocr_text.strip():
            return ""
        
        # Truncate if too long to avoid timeout
        original_length = len(ocr_text)
        if len(ocr_text) > max_length:
            ocr_text = ocr_text[:max_length]
            truncated = True
        else:
            truncated = False
        
        prompt = self.create_correction_prompt(ocr_text)
        
        try:
            # Call Ollama API with longer timeout
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": temperature,
                "options": {
                    "num_predict": 1000  # Limit response length
                }
            }
            
            response = requests.post(self.api_url, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                corrected = result.get('response', '').strip()
                
                if truncated:
                    print(f"(truncated {original_length} → {max_length} chars) ", end="")
                
                return corrected
            else:
                print(f"Error: API returned status {response.status_code}")
                return ocr_text
                
        except requests.exceptions.Timeout:
            print(f"(timeout - using original) ", end="")
            return ocr_text
        except Exception as e:
            print(f"Error: {e}")
            return ocr_text
    
    def correct_batch(self, ocr_results, output_dir="outputs/llm_corrected"):
        """
        Correct multiple OCR results
        
        Args:
            ocr_results: Dictionary mapping filenames to OCR text
            output_dir: Directory to save corrected results
        
        Returns:
            Dictionary mapping filenames to corrected text
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        corrected_results = {}
        
        print(f"\nCorrecting {len(ocr_results)} texts with {self.model}...")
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
        
        print("-" * 60)
        print(f"✓ Saved {len(corrected_results)} corrected texts to {output_dir}/")
        
        return corrected_results


# Test function
if __name__ == "__main__":
    # Test with a sample OCR output
    sample_ocr = """e Exit — Insitrucc ión de christiana y política cortesania con Dios y con los hombres — Fausto Agustín de Buendia _
= T Q O AM

.. | % INSTRUCCION €
CHRISTIANA , Y POLITICA"""
    
    print("=" * 60)
    print("Testing LLM Correction")
    print("=" * 60)
    
    corrector = LLMCorrector(model="llama3")
    
    print("\nOriginal OCR:")
    print("-" * 60)
    print(sample_ocr)
    
    print("\n\nCorrecting with LLM...")
    print("-" * 60)
    
    corrected = corrector.correct_text(sample_ocr)
    
    print("\nCorrected Text:")
    print("-" * 60)
    print(corrected)
    
    print("\n" + "=" * 60)
    print("✓ Test complete!")
    print("=" * 60)
