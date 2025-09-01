import zstandard
import os
import json
import logging
from datetime import datetime

# Configuration settings
input_file = r"/Users/macster/Downloads/programming_comments.zst"
output_file = r"/Users/macster/Downloads/programming_comments_output"
output_format = "txt"  # Output will be in txt format
field = None           # No filtering, include all comments
values = []            # Empty value list since we're not filtering
exact_match = False    # No exact match filtering
single_field = None    # Ensure we capture all metadata

# Logging setup
log = logging.getLogger("bot")
log.setLevel(logging.INFO)
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s: %(message)s')
log.addHandler(logging.StreamHandler())

def write_line_json(handle, obj):
    # Writes the entire JSON object as a single line in the txt file
    handle.write(json.dumps(obj))
    handle.write("\n")

def read_lines_zst(file_name):
    with open(file_name, 'rb') as file_handle:
        buffer = ''
        reader = zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(file_handle)
        while True:
            chunk = reader.read(2**27)
            if not chunk:
                break
            lines = (buffer + chunk.decode()).split("\n")

            for line in lines[:-1]:
                yield line.strip()

            buffer = lines[-1]
        reader.close()

def process_file(input_file, output_file, output_format):
    output_path = f"{output_file}.{output_format}"
    handle = open(output_path, 'w', encoding='UTF-8')
    log.info(f"Processing input: {input_file}, output: {output_path}")

    for line in read_lines_zst(input_file):
        try:
            obj = json.loads(line)  # Load JSON line-by-line
            write_line_json(handle, obj)  # Write the full object to txt file
        except json.JSONDecodeError as err:
            log.warning(f"Line decoding failed: {err}")
            log.warning(line)

    handle.close()
    log.info("Processing complete.")

if __name__ == "__main__":
    process_file(input_file, output_file, output_format)
