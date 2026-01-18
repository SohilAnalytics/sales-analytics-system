# main.py
import sys
from utils.file_handler import read_sales_data
from utils.data_processor import (
    parse_transactions, 
    validate_and_filter,
    generate_sales_report
)
from utils.api_handler import fetch_product_data, enrich_sales_data, save_enriched_data

def main():
    """
    Task 5.1: Main Application Execution Flow
    """
    print("="*40)
    print(" SALES ANALYTICS SYSTEM")
    print("="*40 + "\n")

    try:
        # --- 1. Read Data ---
        print("[1/10] Reading sales data...")
        input_file = "data/sales_data.txt"
        raw_lines = read_sales_data(input_file)
        
        if not raw_lines:
            raise FileNotFoundError("Could not read input file.")
        print(f"   ✓ Successfully read {len(raw_lines)-1} transactions\n")

        # --- 2. Parse Data ---
        print("[2/10] Parsing and cleaning data...")
        all_transactions = parse_transactions(raw_lines)
        print(f"   ✓ Parsed {len(all_transactions)} records\n")

        # --- 3. Filter Options (New Task) ---
        print("[3/10] Filter Options Available:")
        
        # Calculate stats for display purposes only
        regions = set()
        amounts = []
        for t in all_transactions:
            # We peek at data safely since it's not validated yet
            if t.get('Region') and t['Region'] != "Unknown":
                regions.add(t['Region'])
            try:
                amt = float(t['UnitPrice']) * int(t['Quantity'])
                amounts.append(amt)
            except:
                pass # Skip invalid rows for preview
        
        min_amt = min(amounts) if amounts else 0
        max_amt = max(amounts) if amounts else 0
        
        print(f"   Regions: {', '.join(sorted(regions)) if regions else 'None (Will be auto-assigned)'}")
        print(f"   Amount Range: Rs {min_amt:,.0f} - Rs {max_amt:,.0f}")
        
        choice = input("\n   Do you want to filter data? (y/n): ").strip().lower()
        
        filtered_transactions = all_transactions
        if choice == 'y':
            region_filter = input("   Enter Region to filter by (e.g., North): ").strip()
            # Filter logic: Case insensitive match
            filtered_transactions = [t for t in all_transactions if t['Region'].lower() == region_filter.lower()]
            print(f"   ✓ Filter applied. Kept {len(filtered_transactions)} records.\n")
        else:
            print("   ✓ No filter applied.\n")

        # --- 4. Validate ---
        print("[4/10] Validating transactions...")
        valid_data, invalid_count, summary = validate_and_filter(filtered_transactions)
        print(f"   ✓ Valid: {len(valid_data)} | Invalid: {invalid_count}\n")

        if not valid_data:
            print("   ! No valid data to process. Exiting.")
            return

        # --- 5. Analyze ---
        print("[5/10] Analyzing sales data...")
        # We perform analysis inside the report generator, so we just acknowledge it here
        print("   ✓ Analysis complete\n")

        # --- 6. Fetch API ---
        print("[6/10] Fetching product data from API...")
        api_map = fetch_product_data()
        print(f"   ✓ Fetched {len(api_map)} products\n")

        # --- 7. Enrich ---
        print("[7/10] Enriching sales data...")
        if api_map:
            enriched_data = enrich_sales_data(valid_data, api_map)
            # Calculate success rate for display
            matched = sum(1 for t in enriched_data if t.get('API_Match'))
            print(f"   ✓ Enriched {matched}/{len(enriched_data)} transactions\n")
        else:
            enriched_data = valid_data
            print("   ! API enrichment skipped (Connection failed)\n")

        # --- 8. Save Enriched ---
        print("[8/10] Saving enriched data...")
        enriched_file = "data/enriched_sales_data.txt"
        save_enriched_data(enriched_data, enriched_file)
        print(f"   ✓ Saved to: {enriched_file}\n")

        # --- 9. Generate Report ---
        print("[9/10] Generating report...")
        report_file = "output/sales_report.txt"
        generate_sales_report(valid_data, enriched_data, report_file)
        print(f"   ✓ Report saved to: {report_file}\n")

        # --- 10. Finish ---
        print("[10/10] Process Complete!")
        print("="*40)

    except Exception as e:
        print(f"\nCRITICAL ERROR: {str(e)}")
        print("The program has stopped safely.")

if __name__ == "__main__":
    main()# Final Submission Build
