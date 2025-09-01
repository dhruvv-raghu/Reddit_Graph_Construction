import os
import json

# Paths to the input and output files
input_file = "programming_submissions_output.txt"  # Name of your large text file with JSON objects
output_folder = "output_sub_splits"  # Folder to save split files
num_files = 100  # Number of files to split into

# Ensure output directory exists
os.makedirs(output_folder, exist_ok=True)

def split_json_file_line_by_line(input_file, output_folder, num_files):
    # Count total lines (JSON objects) in the input file
    with open(input_file, 'r', encoding='utf-8') as file:
        total_lines = sum(1 for _ in file)
    
    # Calculate the number of lines per split file
    lines_per_file = total_lines // num_files
    remainder = total_lines % num_files

    file_count = 0
    line_count = 0
    current_file = None
    output_path = None

    # Read the file line-by-line and write to output files
    with open(input_file, 'r', encoding='utf-8') as file:
        for line in file:
            # If starting a new file or if the line count exceeds the lines_per_file threshold
            if line_count == 0 or line_count == lines_per_file + (1 if file_count < remainder else 0):
                # Close previous file if open
                if current_file:
                    current_file.close()

                # Define new output file name and open it
                output_path = os.path.join(output_folder, f"output_split_{file_count + 1}.json")
                current_file = open(output_path, 'w', encoding='utf-8')
                file_count += 1
                line_count = 0  # Reset line counter for the new file

            # Write current line as a JSON object in the output file
            json.dump(json.loads(line.strip()), current_file, indent=4)
            current_file.write('\n')
            line_count += 1

    # Close the last file if it was open
    if current_file:
        current_file.close()

    print(f"Splitting complete. {num_files} files created in '{output_folder}'.")

# Run the split function
split_json_file_line_by_line(input_file, output_folder, num_files)
