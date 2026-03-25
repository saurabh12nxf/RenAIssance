"""
Evaluation Metrics for OCR
Calculate CER (Character Error Rate) and WER (Word Error Rate)
"""

import Levenshtein
from jiwer import wer
from pathlib import Path
import json

class OCREvaluator:
    def __init__(self):
        """Initialize evaluator"""
        pass
    
    def calculate_cer(self, reference, hypothesis):
        """
        Calculate Character Error Rate
        
        Args:
            reference: Ground truth text
            hypothesis: OCR/LLM output text
        
        Returns:
            CER as percentage
        """
        if not reference:
            return 0.0
        
        # Calculate Levenshtein distance (edit distance)
        distance = Levenshtein.distance(reference, hypothesis)
        
        # CER = (edit distance / length of reference) * 100
        cer = (distance / len(reference)) * 100
        
        return cer
    
    def calculate_wer(self, reference, hypothesis):
        """
        Calculate Word Error Rate
        
        Args:
            reference: Ground truth text
            hypothesis: OCR/LLM output text
        
        Returns:
            WER as percentage
        """
        if not reference.strip():
            return 0.0
        
        try:
            # Calculate WER using jiwer
            wer_score = wer(reference, hypothesis) * 100
            return wer_score
        except:
            return 0.0
    
    def evaluate_single(self, reference, hypothesis):
        """
        Evaluate a single text pair
        
        Args:
            reference: Ground truth text
            hypothesis: OCR/LLM output text
        
        Returns:
            Dictionary with CER and WER
        """
        cer = self.calculate_cer(reference, hypothesis)
        wer_score = self.calculate_wer(reference, hypothesis)
        
        return {
            'cer': round(cer, 2),
            'wer': round(wer_score, 2),
            'ref_length': len(reference),
            'hyp_length': len(hypothesis)
        }
    
    def evaluate_batch(self, references, hypotheses):
        """
        Evaluate multiple text pairs
        
        Args:
            references: Dictionary of ground truth texts
            hypotheses: Dictionary of OCR/LLM outputs
        
        Returns:
            Dictionary with average metrics and per-file results
        """
        results = {}
        total_cer = 0
        total_wer = 0
        count = 0
        
        for filename in references.keys():
            if filename in hypotheses:
                ref = references[filename]
                hyp = hypotheses[filename]
                
                metrics = self.evaluate_single(ref, hyp)
                results[filename] = metrics
                
                total_cer += metrics['cer']
                total_wer += metrics['wer']
                count += 1
        
        # Calculate averages
        avg_cer = total_cer / count if count > 0 else 0
        avg_wer = total_wer / count if count > 0 else 0
        
        return {
            'average': {
                'cer': round(avg_cer, 2),
                'wer': round(avg_wer, 2),
                'num_files': count
            },
            'per_file': results
        }
    
    def compare_systems(self, ground_truth_dir, ocr_dir, llm_dir):
        """
        Compare OCR vs LLM performance
        
        Args:
            ground_truth_dir: Directory with ground truth files
            ocr_dir: Directory with OCR outputs
            llm_dir: Directory with LLM corrected outputs
        
        Returns:
            Comparison results
        """
        ground_truth_dir = Path(ground_truth_dir)
        ocr_dir = Path(ocr_dir)
        llm_dir = Path(llm_dir)
        
        # Load ground truth
        ground_truth = {}
        for gt_file in ground_truth_dir.glob("*.txt"):
            with open(gt_file, 'r', encoding='utf-8') as f:
                ground_truth[gt_file.name] = f.read()
        
        # Load OCR outputs
        ocr_outputs = {}
        for ocr_file in ocr_dir.glob("*.txt"):
            with open(ocr_file, 'r', encoding='utf-8') as f:
                ocr_outputs[ocr_file.name] = f.read()
        
        # Load LLM outputs
        llm_outputs = {}
        for llm_file in llm_dir.glob("*.txt"):
            with open(llm_file, 'r', encoding='utf-8') as f:
                llm_outputs[llm_file.name] = f.read()
        
        # Evaluate OCR
        print("\nEvaluating OCR outputs...")
        ocr_results = self.evaluate_batch(ground_truth, ocr_outputs)
        
        # Evaluate LLM
        print("Evaluating LLM outputs...")
        llm_results = self.evaluate_batch(ground_truth, llm_outputs)
        
        # Calculate improvement
        cer_improvement = ocr_results['average']['cer'] - llm_results['average']['cer']
        wer_improvement = ocr_results['average']['wer'] - llm_results['average']['wer']
        
        return {
            'ocr': ocr_results,
            'llm': llm_results,
            'improvement': {
                'cer': round(cer_improvement, 2),
                'wer': round(wer_improvement, 2),
                'cer_percent': round((cer_improvement / ocr_results['average']['cer']) * 100, 2) if ocr_results['average']['cer'] > 0 else 0,
                'wer_percent': round((wer_improvement / ocr_results['average']['wer']) * 100, 2) if ocr_results['average']['wer'] > 0 else 0
            }
        }


# Test function
if __name__ == "__main__":
    # Simple test
    evaluator = OCREvaluator()
    
    reference = "Hello world, this is a test."
    hypothesis = "Helo world, this is test."
    
    print("=" * 60)
    print("Testing Evaluator")
    print("=" * 60)
    
    print(f"\nReference:  {reference}")
    print(f"Hypothesis: {hypothesis}")
    
    metrics = evaluator.evaluate_single(reference, hypothesis)
    
    print(f"\nCER: {metrics['cer']}%")
    print(f"WER: {metrics['wer']}%")
    
    print("\n" + "=" * 60)
    print("✓ Evaluator working!")
    print("=" * 60)
