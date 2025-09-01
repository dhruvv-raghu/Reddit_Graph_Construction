import zstandard
import os
import json
import sys
import csv
from datetime import datetime
import logging.handlers

input_file = "/Users/macster/Downloads/programming_submissions.zst"
output_file = "/Users/macster/Downloads/programming_submissions_output"
output_format = "txt"
# Disable filters to retrieve all data
field = None
values = []
values_file = None
exact_match = False
single_field = None

# Date range set broadly to capture all entries
from_date = datetime.strptime("2005-01-01", "%Y-%m-%d")
to_date = datetime.strptime("2030-12-31", "%Y-%m-%d")

# Logging setup
log = logging.getLogger("bot")
log.setLevel(logging.INFO)
log_formatter = logging.Formatter('%(asctime)s - %(levelname)s: %(message)s')
log_str_handler = logging.StreamHandler()
log_str_handler.setFormatter(log_formatter)
log.addHandler(log_str_handler)
if not os.path.exists("logs"):
    os.makedirs("logs")
log_file_handler = logging.handlers.RotatingFileHandler(os.path.join("logs", "bot.log"), maxBytes=1024*1024*16, backupCount=5)
log_file_handler.setFormatter(log_formatter)
log.addHandler(log_file_handler)

def write_line_zst(handle, line):
    handle.write(line.encode('utf-8'))
    handle.write("\n".encode('utf-8'))

def write_line_json(handle, obj):
    handle.write(json.dumps(obj))
    handle.write("\n")

def write_line_csv(writer, obj, is_submission):
    output_list = []
    output_list.append(str(obj.get('score', '')))  # default to empty string if missing
    output_list.append(datetime.fromtimestamp(int(obj.get('created_utc', 0))).strftime("%Y-%m-%d"))
    
    if is_submission:
        output_list.append(obj.get('title', ''))  # Use an empty string if 'title' is missing
    output_list.append(f"u/{obj.get('author', 'unknown')}")  # Use 'unknown' if 'author' is missing
    
    # Check for 'permalink' field and handle if missing
    if 'permalink' in obj:
        output_list.append(f"https://www.reddit.com{obj['permalink']}")
    else:
        output_list.append('')  # or use a placeholder if needed

    if is_submission:
        if obj.get('is_self', False):
            output_list.append(obj.get('selftext', ''))
        else:
            output_list.append(obj.get('url', ''))
    else:
        output_list.append(obj.get('body', ''))

    writer.writerow(output_list)


def read_and_decode(reader, chunk_size, max_window_size, previous_chunk=None, bytes_read=0):
    chunk = reader.read(chunk_size)
    bytes_read += chunk_size
    if previous_chunk is not None:
        chunk = previous_chunk + chunk
    try:
        return chunk.decode()
    except UnicodeDecodeError:
        if bytes_read > max_window_size:
            raise UnicodeError(f"Unable to decode frame after reading {bytes_read:,} bytes")
        log.info(f"Decoding error with {bytes_read:,} bytes, reading another chunk")
        return read_and_decode(reader, chunk_size, max_window_size, chunk, bytes_read)

def read_lines_zst(file_name):
    with open(file_name, 'rb') as file_handle:
        buffer = ''
        reader = zstandard.ZstdDecompressor(max_window_size=2**31).stream_reader(file_handle)
        while True:
            chunk = read_and_decode(reader, 2**27, (2**29) * 2)

            if not chunk:
                break
            lines = (buffer + chunk).split("\n")

            for line in lines[:-1]:
                yield line.strip(), file_handle.tell()

            buffer = lines[-1]

        reader.close()

def process_file(input_file, output_file, output_format, field, values, from_date, to_date, single_field, exact_match):
    output_path = f"{output_file}.{output_format}"
    is_submission = "submission" in input_file
    log.info(f"Input: {input_file} : Output: {output_path} : Is submission {is_submission}")
    writer = None
    if output_format == "zst":
        handle = zstandard.ZstdCompressor().stream_writer(open(output_path, 'wb'))
    elif output_format == "txt":
        handle = open(output_path, 'w', encoding='UTF-8')
    elif output_format == "csv":
        handle = open(output_path, 'w', encoding='UTF-8', newline='')
        writer = csv.writer(handle)
    else:
        log.error(f"Unsupported output format {output_format}")
        sys.exit()

    file_size = os.stat(input_file).st_size
    matched_lines = 0
    total_lines = 0
    for line, file_bytes_processed in read_lines_zst(input_file):
        total_lines += 1
        if total_lines % 100000 == 0:
            log.info(f"{total_lines:,} : {matched_lines:,} : {file_bytes_processed:,}:{(file_bytes_processed / file_size) * 100:.0f}%")

        try:
            obj = json.loads(line)
            created = datetime.utcfromtimestamp(int(obj['created_utc']))

            if created < from_date or created > to_date:
                continue

            matched_lines += 1
            if output_format == "zst":
                write_line_zst(handle, line)
            elif output_format == "csv":
                write_line_csv(writer, obj, is_submission)
            elif output_format == "txt":
                write_line_json(handle, obj)
        except (KeyError, json.JSONDecodeError) as err:
            log.warning(f"Error processing line: {err}")
            log.warning(line)

    handle.close()
    log.info(f"Complete : {total_lines:,} : {matched_lines:,}")

if __name__ == "__main__":
    input_files = []
    if os.path.isdir(input_file):
        if not os.path.exists(output_file):
            os.makedirs(output_file)
        for file in os.listdir(input_file):
            if not os.path.isdir(file) and file.endswith(".zst"):
                input_name = os.path.splitext(os.path.splitext(os.path.basename(file))[0])[0]
                input_files.append((os.path.join(input_file, file), os.path.join(output_file, input_name)))
    else:
        input_files.append((input_file, output_file))
    log.info(f"Processing {len(input_files)} files")
    for file_in, file_out in input_files:
        process_file(file_in, file_out, output_format, field, values, from_date, to_date, single_field, exact_match)
