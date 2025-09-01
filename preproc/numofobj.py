import pandas as pd
import glob
import json

# Path to the folder containing JSON files
json_folder_path = '/Users/macster/python-adv/output_splits'  # Replace with the correct folder path
json_files = glob.glob(f'{json_folder_path}/*.json')  # Get all JSON files in the folder

# Check if any files were found
if not json_files:
    print("No JSON files found in the specified folder.")
else:
    print(f"Found {len(json_files)} JSON files.")

# Initialize a list to store DataFrames
dataframes = []

# Process each JSON file
for file in json_files:
    try:
        # Read the file and process line by line
        with open(file, 'r') as f:
            for line in f:
                try:
                    data = json.loads(line.strip())  # Parse the JSON line
                    df = pd.json_normalize(data)    # Convert JSON to a DataFrame
                    dataframes.append(df)           # Append to the list
                except json.JSONDecodeError as e:
                    print(f"Skipping invalid JSON line in file {file}: {e}")
    except Exception as e:
        print(f"Error reading file {file}: {e}")

# Combine all DataFrames and export to a CSV file
if dataframes:
    combined_df = pd.concat(dataframes, ignore_index=True)
    combined_df.to_csv('combined_output.csv', index=False)
    print("CSV file created successfully: combined_output.csv")
else:
    print("No valid JSON data to combine.")
