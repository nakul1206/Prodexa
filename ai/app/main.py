import argparse
import json
import os
import pandas as pd
from app.analysis import generate_dataset_profile
from app.pipeline import process_product, process_dataset
from app.delivery_mapper import get_expected_columns, map_to_delivery_format
import csv
from app.config import MAX_ROWS

def main():
    parser = argparse.ArgumentParser(description="PRODEXA Phase 2 AI Engine")
    parser.add_argument("--inspect", action="store_true", help="Generate dataset profile")
    parser.add_argument("--sample", action="store_true", help="Process 1 record and output samples")
    parser.add_argument("--process", action="store_true", help="Process dataset up to MAX_ROWS")
    parser.add_argument("--evaluate", action="store_true", help="Evaluate generated output")
    
    args = parser.parse_args()
    
    INPUT_CSV = "data/input/Unihack_ Sample Dataset - Input.csv"
    EXPECTED_CSV = "data/input/Unihack_ Expected Output - Delivery Format.csv"
    
    if args.inspect:
        print("Inspecting dataset...")
        profile = generate_dataset_profile(INPUT_CSV, EXPECTED_CSV, "data/output/dataset_profile.json")
        print(f"Profile generated with {profile['input_row_count']} input rows.")
        
    if args.sample:
        print("Running sample extraction...")
        with open(INPUT_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)
            
        expected_cols = get_expected_columns(EXPECTED_CSV)
        try:
            pi = process_product(row, INPUT_CSV, expected_cols)
            
            with open("data/output/sample_product_intelligence.json", "w") as f:
                f.write(pi.model_dump_json(indent=2))
                
            delivery_row = map_to_delivery_format(pi, expected_cols)
            
            with open("data/output/sample_delivery.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=expected_cols)
                writer.writeheader()
                writer.writerow(delivery_row)
                
            print("Sample processing complete.")
        except Exception as e:
            print(f"Sample processing failed: {e}")
        
    if args.process:
        print(f"Processing dataset (limit {MAX_ROWS} rows)...")
        process_dataset(INPUT_CSV, "data/output/generated_delivery.csv", EXPECTED_CSV, MAX_ROWS)
        print("Batch processing complete.")
        
    if args.evaluate:
        print("Evaluating dataset...")
        if not os.path.exists("data/output/generated_delivery.csv"):
            print("No generated delivery CSV found.")
            return
            
        from app.evaluator import evaluate_dataset
        report = evaluate_dataset("data/output/generated_delivery.csv", EXPECTED_CSV)
        with open("data/output/evaluation_report.json", "w") as f:
            json.dump(report, f, indent=2)
            
        print("Evaluation report generated.")
        
    if not any(vars(args).values()):
        parser.print_help()

if __name__ == "__main__":
    main()
