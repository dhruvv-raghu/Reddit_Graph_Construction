import json
import os

def split_json_array(input_file, output_dir, n_splits):
    # Load the JSON file
    with open(input_file, 'r') as file:
        data = json.load(file)
    
    # Ensure the data is a list
    if not isinstance(data, list):
        raise ValueError("Input JSON file must contain an array at the top level.")
    
    # Calculate split size
    total_items = len(data)
    split_size = total_items // n_splits
    remainder = total_items % n_splits

    # Create output directory if not exists
    os.makedirs(output_dir, exist_ok=True)

    # Split and save the files
    start = 0
    for i in range(n_splits):
        # Add the remainder to the first few splits
        end = start + split_size + (1 if i < remainder else 0)
        split_data = data[start:end]
        start = end
        
        # Write split data to a new JSON file
        output_file = os.path.join(output_dir, f'split_{i + 1}.json')
        with open(output_file, 'w') as out_file:
            json.dump(split_data, out_file, indent=4)
        
        print(f"Split {i + 1} saved to {output_file}")

# Example Usage
input_json = 'output2.json'  # Path to the input JSON file
output_folder = 'sub_splits'  # Folder to save the split files
number_of_splits = 100  # Number of splits you want

split_json_array(input_json, output_folder, number_of_splits)
