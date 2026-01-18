# utils/api_handler.py
import requests

def fetch_product_data():
    """
    Task 3.1: Fetch product data from DummyJSON API.
    Returns: dict mapping product ID (int) to product details (dict)
    """
    # We fetch 194 products to ensure we cover all potential IDs
    url = "https://dummyjson.com/products?limit=194"
    print(f"--- connecting to {url} ---")
    
    try:
        response = requests.get(url)
        # Check if the website replied successfully (Code 200)
        if response.status_code != 200:
            print(f"Error: API returned status {response.status_code}")
            return {}
            
        data = response.json()
        
        # Create a lookup dictionary: {id: product_data}
        # This makes it super fast to find products later
        product_map = {}
        for p in data['products']:
            p_id = p['id']
            product_map[p_id] = {
                'category': p.get('category', 'Unknown'),
                'brand': p.get('brand', 'Unknown'),
                'rating': p.get('rating', 0.0)
            }
        return product_map
        
    except Exception as e:
        print(f"Critical Error fetching API data: {e}")
        return {}

def enrich_sales_data(transactions, product_mapping):
    """
    Task 3.2: Merge transaction data with API data.
    """
    enriched_transactions = []
    
    for t in transactions:
        # Create a copy so we don't mess up the original dictionary
        new_t = t.copy()
        
        # 1. Extract Numeric ID from "P101" -> 101
        p_str = new_t['ProductID'] # e.g., "P101"
        
        api_match = False
        category = None
        brand = None
        rating = None
        
        # Logic: Check if it starts with 'P' and the rest is a number
        if p_str.startswith('P') and p_str[1:].isdigit():
            p_id = int(p_str[1:])
            
            # 2. Look up in our API map
            if p_id in product_mapping:
                api_data = product_mapping[p_id]
                category = api_data['category']
                brand = api_data['brand']
                rating = api_data['rating']
                api_match = True
        
        # 3. Add new fields (Requirements from Q4)
        new_t['API_Category'] = category
        new_t['API_Brand'] = brand
        new_t['API_Rating'] = rating
        new_t['API_Match'] = api_match
        
        enriched_transactions.append(new_t)
        
    return enriched_transactions

def save_enriched_data(enriched_transactions, filename='data/enriched_sales_data.txt'):
    """
    Task 3.2 (Helper): Save enriched transactions back to file.
    """
    with open(filename, 'w', encoding='utf-8') as f:
        # Header with new columns
        header = "TransactionID|Date|ProductID|ProductName|Quantity|UnitPrice|CustomerID|Region|API_Category|API_Brand|API_Rating|API_Match\n"
        f.write(header)
        
        for t in enriched_transactions:
            # Handle None values nicely for the text file
            cat = t['API_Category'] if t['API_Category'] else 'None'
            brand = t['API_Brand'] if t['API_Brand'] else 'None'
            rating = str(t['API_Rating']) if t['API_Rating'] is not None else 'None'
            match = str(t['API_Match'])
            
            line = f"{t['TransactionID']}|{t['Date']}|{t['ProductID']}|{t['ProductName']}|{t['Quantity']}|{t['UnitPrice']}|{t['CustomerID']}|{t['Region']}|{cat}|{brand}|{rating}|{match}\n"
            f.writelines(line)
            
    print(f"Success! Enriched data saved to {filename}")