import json
import os
from pathlib import Path

def clean_json_object(obj, fields_to_keep=None):
    """
    Clean a JSON object by keeping only specified fields.
    If fields_to_keep is None, keep only essential fields as an example.
    """
    if fields_to_keep is None:
        # Example of fields to keep - modify this list as needed
        fields_to_keep = {
            'body', 'link_id', 'score', 'ups', 'author','parent_id', 'id'
        }
    
    return {k: v for k, v in obj.items() if k in fields_to_keep}

def process_json_file(input_path, output_path, fields_to_keep=None):
    """
    Process a single JSON file and write the cleaned version.
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle both single objects and lists of objects
        if isinstance(data, list):
            cleaned_data = [clean_json_object(obj, fields_to_keep) for obj in data]
        else:
            cleaned_data = clean_json_object(data, fields_to_keep)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, indent=4)
            
        print(f"Processed: {input_path} -> {output_path}")
        
    except Exception as e:
        print(f"Error processing {input_path}: {str(e)}")

def process_folder(input_folder, output_folder, fields_to_keep=None):
    """
    Process all JSON files in a folder and its subfolders.
    """
    # Create output folder if it doesn't exist
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    
    # Process all JSON files in the folder and subfolders
    for root, _, files in os.walk(input_folder):
        for file in files:
            if file.lower().endswith('.json'):
                # Construct input and output paths
                input_path = os.path.join(root, file)
                
                # Maintain the same directory structure in output folder
                relative_path = os.path.relpath(root, input_folder)
                output_root = os.path.join(output_folder, relative_path)
                Path(output_root).mkdir(parents=True, exist_ok=True)
                
                output_path = os.path.join(output_root, file)
                
                # Process the file
                process_json_file(input_path, output_path, fields_to_keep)

if __name__ == "__main__":
    # Example usage
    input_folder = "sub_splits"  # folder containing your JSON files
    output_folder = "sub_jsons"  # folder where processed files will be saved
    
    # Specify which fields you want to keep
    fields_to_keep = {'author', 'id', 'score', 'title', 'url'}
    process_folder(input_folder, output_folder, fields_to_keep)
