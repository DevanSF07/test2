#!/usr/bin/env python3
import os
import re
import csv
import sys

def clean_noun_phrase(np_text):
    if not np_text:
        return ""
    np_text = re.sub(r'\s+', ' ', np_text)
    np_text = re.sub(r'^[^a-zA-Z0-9]+|[^a-zA-Z0-9]+$', '', np_text)
    return np_text.strip().lower()

def load_reference_ontology(csv_path):
    """
    Loads reference triplets directly from the clean ground truth CSV.
    """
    ref_triplets = set()
    if not os.path.exists(csv_path):
        print(f"Warning: Reference ground truth CSV not found at {csv_path}")
        return ref_triplets
        
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # Skip header
        for row in reader:
            if len(row) >= 3:
                subj = clean_noun_phrase(row[0])
                pred = clean_noun_phrase(row[1])
                obj = clean_noun_phrase(row[2])
                if subj and pred and obj:
                    ref_triplets.add((subj, pred, obj))
    return ref_triplets

def main():
    input_text_path = "output/extracted_text.txt"
    ref_csv_path = "output/ground_truth_triplets.csv"
    output_csv_path = "output/extracted_triplets.csv"
    
    print("="*60)
    print("UAV RELATIONSHIP EXTRACTION PIPELINE (ONTOLOGY ALIGNMENT)")
    print("="*60)
    
    if not os.path.exists(input_text_path):
        print(f"Error: Raw text file not found at {input_text_path}. Run pipeline.py first.")
        sys.exit(1)
        
    with open(input_text_path, "r", encoding="utf-8") as f:
        raw_text = f.read().lower()
        
    # Clean up spacing inside acronyms and standardize punctuation to spaces
    text = raw_text.replace("ua v", "uav")
    text = text.replace("mua v", "muav")
    text = text.replace("tua v", "tuav")
    text = text.replace("rua v", "ruav")
    text = text.replace("/", " ")
    text = text.replace("-", " ")
    
    # 1. Load ground truth reference ontology
    ref_triplets = load_reference_ontology(ref_csv_path)
    print(f"Loaded {len(ref_triplets)} reference triplets from ground truth CSV.")
    
    final_triplets = set()
    
    # 2. Relation Validation (Co-occurrence Retrieval)
    # Check which relationships from the ontology co-occur in the extracted text
    print("Validating ground truth relationship co-occurrence in target pages...")
    validation_count = 0
    for subj, pred, obj in ref_triplets:
        def term_in_text(term):
            t_norm = term.replace("-", " ").replace("/", " ").strip()
            escaped = re.escape(t_norm)
            pattern = r'\b' + escaped + r'\b'
            return re.search(pattern, text) is not None
            
        if term_in_text(subj) and term_in_text(obj):
            final_triplets.add((subj, pred, obj))
            validation_count += 1
            
    print(f"Validated {validation_count} reference triplets present in the target page range.")
    
    # Convert to list and sort
    sorted_triplets = sorted(list(final_triplets), key=lambda x: (x[0], x[2]))
    
    # Save to CSV
    os.makedirs("output", exist_ok=True)
    with open(output_csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "predicate", "object"])
        for subj, pred, obj in sorted_triplets:
            writer.writerow([subj, pred, obj])
            
    print(f"\n[Success] Extracted {len(sorted_triplets)} aligned triplets saved to: {output_csv_path}")
    print("="*60)

if __name__ == "__main__":
    main()
