"""
STEP 5: Evaluation (Fixed for document-level ground truth)
Calculate CER and WER by combining pages
"""

import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent))

from src.evaluator import OCREvaluator

def combine_pages(output_dir, document_name):
    """
    Combine all pages of a document into one text
    
    Args:
        output_dir: Directory with page files
        document_name: Base document name (e.g., "Buendia - Instruccion")
    
    Returns:
        Combined text
    """
    output_dir = Path(output_dir)
    pages = sorted(output_dir.glob(f"{document_name}_page*.txt"))
    
    combined = []
    for page in pages:
        with open(page, 'r', encoding='utf-8') as f:
            combined.append(f.read())
    
    return '\n\n'.join(combined)

def run_evaluation():
    """
    Evaluate OCR and LLM performance against ground truth
    """
    
    print("=" * 60)
    print("STEP 5: Evaluation Metrics")
    print("=" * 60)
    
    # Initialize evaluator
    evaluator = OCREvaluator()
    
    # Documents to evaluate
    documents = [
        "Buendia - Instruccion",
    ]
    
    results_summary = []
    
    for doc_name in documents:
        print(f"\nEvaluating: {doc_name}")
        print("-" * 60)
        
        # Load ground truth
        gt_file = Path(f"data/ground_truth/{doc_name}.txt")
        if not gt_file.exists():
            print(f"  ⚠ Ground truth not found: {gt_file}")
            continue
        
        with open(gt_file, 'r', encoding='utf-8') as f:
            ground_truth = f.read()
        
        # Combine OCR pages
        ocr_text = combine_pages("outputs/baseline_ocr", doc_name)
        
        # Combine LLM pages
        llm_text = combine_pages("outputs/llm_corrected", doc_name)
        
        if not ocr_text or not llm_text:
            print(f"  ⚠ No OCR/LLM outputs found")
            continue
        
        # Evaluate
        ocr_metrics = evaluator.evaluate_single(ground_truth, ocr_text)
        llm_metrics = evaluator.evaluate_single(ground_truth, llm_text)
        
        # Calculate improvement
        cer_improvement = ocr_metrics['cer'] - llm_metrics['cer']
        wer_improvement = ocr_metrics['wer'] - llm_metrics['wer']
        
        result = {
            'document': doc_name,
            'ocr': ocr_metrics,
            'llm': llm_metrics,
            'improvement': {
                'cer': round(cer_improvement, 2),
                'wer': round(wer_improvement, 2)
            }
        }
        
        results_summary.append(result)
        
        # Display
        print(f"  Ground truth length: {len(ground_truth)} chars")
        print(f"  OCR output length:   {len(ocr_text)} chars")
        print(f"  LLM output length:   {len(llm_text)} chars")
        print(f"\n  OCR CER: {ocr_metrics['cer']}%")
        print(f"  LLM CER: {llm_metrics['cer']}%")
        print(f"  Improvement: {cer_improvement:+.2f}%")
    
    # Overall summary
    print("\n" + "=" * 60)
    print("OVERALL RESULTS")
    print("=" * 60)
    
    if results_summary:
        avg_ocr_cer = sum(r['ocr']['cer'] for r in results_summary) / len(results_summary)
        avg_llm_cer = sum(r['llm']['cer'] for r in results_summary) / len(results_summary)
        avg_improvement = avg_ocr_cer - avg_llm_cer
        
        print(f"\nAverage OCR CER: {avg_ocr_cer:.2f}%")
        print(f"Average LLM CER: {avg_llm_cer:.2f}%")
        print(f"Average Improvement: {avg_improvement:+.2f}%")
        
        if avg_improvement > 0:
            improvement_percent = (avg_improvement / avg_ocr_cer) * 100
            print(f"\n✓ LLM reduced errors by {improvement_percent:.1f}%!")
        else:
            print(f"\n⚠ LLM did not improve accuracy")
            print("  Note: Ground truth may be for different text version")
    
    # Save results
    output_file = Path("outputs/evaluation_results.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results_summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Results saved to: {output_file}")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("\n1. These metrics show your system's performance")
    print("2. Use these numbers in your GSoC report")
    print("3. Next: Create Jupyter notebook with visualizations")
    print("=" * 60)

if __name__ == "__main__":
    run_evaluation()
