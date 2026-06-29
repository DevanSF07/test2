#!/usr/bin/env python3
import os
import re
import csv
import subprocess
import sys

def clean_term(term):
    if not term:
        return ""
    # Remove leading numbers (row numbers in spreadsheet image like "139 mini")
    term = re.sub(r'^\d+\s*', '', term)
    # Remove leading/trailing non-alphanumeric chars
    term = re.sub(r'^[^a-zA-Z0-9]+|[^a-zA-Z0-9]+$', '', term)
    term = term.strip().lower()
    
    # Common OCR typo corrections
    replacements = {
        "classi": "class i",
        "rра": "rpa",
        "rрas": "rpas",
        "rрv": "rpv",
        "remntelvnilated": "remotely piloted",
        "ic-a": "is-a",
        "performs n": "performs",
        "unmanned aerial vehicle": "uav",
        "aerialvehicle": "aerial vehicle",
        "globalhawk": "global hawk",
        "pipeline inspectioh": "pipeline inspection",
        "suas": "small uas",
        "smalluavs": "small uavs"
    }
    for k, v in replacements.items():
        if term == k:
            term = v
    return term

def build_csv_from_ocr():
    images_dir = "/Users/devansinghfaujdar/Documents/groundtruth"
    swift_script = "ocr.swift"
    output_csv = "output/ground_truth_triplets.csv"
    
    print("="*60)
    print("BUILDING GROUND TRUTH CSV FROM SCREENSHOTS")
    print("="*60)
    
    if not os.path.exists(swift_script):
        print(f"Error: Swift OCR script not found at {swift_script}")
        sys.exit(1)
        
    print(f"Executing Swift OCR on images in {images_dir}...")
    try:
        # Run ocr.swift using swift interpreter and capture stdout
        result = subprocess.run(["swift", swift_script, images_dir], capture_output=True, text=True, check=True)
        raw_output = result.stdout
    except Exception as e:
        print(f"Error running Swift OCR: {e}")
        sys.exit(1)
        
    print("OCR completed. Parsing relationship rows...")
    
    triplets = set()
    lines = raw_output.split('\n')
    
    for line in lines:
        if "ROW:" not in line:
            continue
        content = line.split("ROW:", 1)[1].strip()
        parts = [p.strip() for p in content.split("|")]
        
        if len(parts) < 3:
            continue
            
        subj = clean_term(parts[0])
        pred = clean_term(parts[1])
        obj = clean_term(parts[2])
        
        # Skip header rows
        if subj in ["subject", "alignment", "close"] or pred in ["predicate", "alignment", "number"]:
            continue
            
        if subj and pred and obj:
            # Map predicates to standard forms
            if "is-a" in pred or "isa" in pred or "is a" in pred or "ic-a" in pred:
                pred = "is a"
            elif "performs" in pred:
                pred = "performs"
            triplets.add((subj, pred, obj))
            
    # Save clean ground truth to CSV
    os.makedirs("output", exist_ok=True)
    with open(output_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "predicate", "object"])
        for s, p, o in sorted(list(triplets), key=lambda x: (x[0], x[2])):
            writer.writerow([s, p, o])
            
    print(f"\n[Success] Created clean ground truth CSV with {len(triplets)} triplets.")
    print(f"Saved to: {output_csv}")
    print("="*60)

if __name__ == "__main__":
    build_csv_from_ocr()
