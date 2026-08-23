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
    parser.add_argument("--process", action="store_true", help="Process dataset up to MAX_ROWS or --limit")
    parser.add_argument("--evaluate", action="store_true", help="Evaluate generated output")
    parser.add_argument("--demo", action="store_true", help="Use fast demo model (openai/gpt-oss-20b)")
    parser.add_argument("--limit", type=int, default=None, help="Explicit row limit to process (overrides MAX_ROWS)")
    parser.add_argument("--clear-cache", action="store_true", help="Clear all cached LLM responses")
    parser.add_argument("--no-cache", action="store_true", help="Bypass and clear LLM cache before run")
    parser.add_argument("--reset-knowledge", action="store_true", help="Wipe brand knowledge base to a completely empty state")
    parser.add_argument("--seed-knowledge", action="store_true", help="Load baseline brand knowledge seed (3M, Milwaukee, Diablo, etc.)")
    parser.add_argument("--show-knowledge", action="store_true", help="Display current learned brand knowledge base")
    
    args = parser.parse_args()

    from app.knowledge_base import get_knowledge_base
    kb = get_knowledge_base()

    if args.reset_knowledge:
        kb.reset(with_seed=False)
        print("[KnowledgeBase] Knowledge base reset to EMPTY state (0 rules).\n", flush=True)

    if args.seed_knowledge:
        kb.seed()
        print("[KnowledgeBase] Baseline knowledge seed loaded successfully.\n", flush=True)

    if args.show_knowledge:
        print("\n=== CURRENT LEARNED BRAND KNOWLEDGE BASE ===")
        print(json.dumps(kb.data, indent=2))
        print("============================================\n")
        if not (args.process or args.sample or args.inspect or args.evaluate):
            return

    CACHE_PATH = "data/output/gemini_cache"
    if args.clear_cache or args.no_cache:
        import shutil
        if os.path.exists(CACHE_PATH):
            shutil.rmtree(CACHE_PATH)
            os.makedirs(CACHE_PATH, exist_ok=True)
            print(f"[Cache] Cleared LLM response cache at {CACHE_PATH}.", flush=True)
    
    from app.config import GROQ_API_KEY, GROQ_MODEL, GROQ_MODEL_DEMO
    active_model = GROQ_MODEL_DEMO if args.demo else GROQ_MODEL
    target_limit = args.limit if args.limit is not None else MAX_ROWS

    INPUT_CSV = "data/input/Unihack_ Sample Dataset - Input.csv"
    EXPECTED_CSV = "data/input/Unihack_ Expected Output - Delivery Format.csv"
    
    if args.inspect:
        print("Inspecting dataset...")
        profile = generate_dataset_profile(INPUT_CSV, EXPECTED_CSV, "data/output/dataset_profile.json")
        print(f"Profile generated with {profile['input_row_count']} input rows.")
        
    if args.sample:
        print(f"Running sample extraction with model '{active_model}'...")
        with open(INPUT_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            row = next(reader)
            
        expected_cols = get_expected_columns(EXPECTED_CSV)
        try:
            pi = process_product(row, INPUT_CSV, expected_cols, model=active_model)
            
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
        import time
        from groq import Groq

        print(f"[Pre-flight] Validating Groq API connection for model '{active_model}'...", flush=True)
        if not GROQ_API_KEY or GROQ_API_KEY.startswith("your_key_here") or GROQ_API_KEY.startswith("gsk_placeholder"):
            print("ERROR: GROQ_API_KEY is not configured or is a placeholder. Please check your .env file.", flush=True)
            return

        try:
            test_client = Groq(api_key=GROQ_API_KEY, timeout=10.0)
            test_client.chat.completions.create(
                model=active_model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=2,
            )
            print(f"[Pre-flight] Groq connection verified successfully for '{active_model}'.\n", flush=True)
        except Exception as e:
            print(f"ERROR: Groq pre-flight validation failed: {e}", flush=True)
            return

        mode_label = "DEMO (fast 20B)" if args.demo else "STANDARD (120B)"
        t_start = time.perf_counter()
        results = process_dataset(INPUT_CSV, "data/output/generated_delivery.csv", EXPECTED_CSV, max_rows=target_limit, model=active_model)
        elapsed = time.perf_counter() - t_start
        skipped_count = target_limit - len(results)
        rate = elapsed / len(results) if len(results) > 0 else 0.0
        status_suffix = f" ({skipped_count} skipped/pending)" if skipped_count > 0 else ""
        print(f"\nBatch complete: {len(results)}/{target_limit} rows delivered{status_suffix} in {elapsed:.1f}s (avg {rate:.2f}s/row).\n", flush=True)
        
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
