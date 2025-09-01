import json
import re

def extract_json_from_logs(log_file, output_file):
    data = []
    json_pattern = re.compile(r'\{.*\}')  # Regular expression to match JSON objects

    with open(log_file, 'r') as f:
        for line in f:
            match = json_pattern.search(line)  # Find JSON object in line
            if match:
                try:
                    json_obj = json.loads(match.group())  # Parse the JSON object
                    data.append(json_obj)  # Add to list
                except json.JSONDecodeError:
                    print(f"Skipping invalid JSON line: {line}")

    # Write the list of JSON objects to a JSON file
    with open(output_file, 'w') as f_out:
        json.dump(data, f_out, indent=2)

    print(f"Data has been written to {output_file}")

# Usage example
log_file = '/Users/macster/python-adv/logs/bot5.log'  # Path to your log file
output_file = '/Users/macster/Downloads/comments5.json'  # Path for output JSON file
extract_json_from_logs(log_file, output_file)
