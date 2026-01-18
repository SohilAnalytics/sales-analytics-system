# utils/file_handler.py
import os

def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues.
    """
    # 1. List of "languages" (encodings) to try reading the file with
    encodings_to_try = ['utf-8', 'latin-1', 'cp1252']
    
    # 2. Check if file exists first (Error Handling)
    if not os.path.exists(filename):
        print(f"Error: The file '{filename}' was not found.")
        return []

    # 3. Try opening the file with each encoding until one works
    for encoding in encodings_to_try:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                # Read all lines into a list
                all_lines = file.readlines()
                
                # If file is empty, stop here
                if not all_lines:
                    return []

                # 4. Skip the header row (The first line)
                # We start taking lines from index 1 (the second line) to the end
                data_lines = all_lines[1:]
                
                # 5. Remove empty lines
                # This list comprehension keeps a line only if line.strip() is not empty
                valid_lines = [line for line in data_lines if line.strip()]
                
                print(f"Successfully read file using {encoding} encoding.")
                return valid_lines
                
        except UnicodeDecodeError:
            # If the computer can't read it with this encoding, try the next one
            continue
            
    # If we tried all encodings and failed:
    print("Error: Could not read file with any of the known encodings.")
    return []