import json

# Input and output file paths
input_file = "data_folder/programming_submissions_output.txt"  # Replace with your input file name
output_file = "output2.json"

# Read the input file
with open(input_file, "r") as file:
    lines = file.readlines()

# Parse and collect JSON objects
json_objects = []
for line in lines:
    try:
        obj = json.loads(line)
        json_objects.append(obj)
    except json.JSONDecodeError:
        pass  # Skip lines that aren't valid JSON

# Write the JSON array to the output file in a minified format
with open(output_file, "w") as file:
    json.dump(json_objects, file, separators=(",", ":"))

print(f"Processed JSON written to {output_file}")
