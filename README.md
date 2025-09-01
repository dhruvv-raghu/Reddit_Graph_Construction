# Reddit Data Processing and Neo4j Analysis Pipeline 

---

## Project Structure

Here is the directory structure:

```
SC Project/
│
├── Code_Notebook_Data/
│   ├── preproc/
│   │   ├── processer.py
│   │   ├── forjson.py
│   │   ├── json_clean.py
│   │   ├── splitter.py
│   │   ├── text_to_json.py
│   │   ├── correction.py
│   │   ├── extractor.py
│   │   └── numofobj.py
│   │
│   ├── reddit_monthly_processed.csv
│   └── ... (other raw/processed JSON and data files)
│
├── n4j.py
├── SC_Bigquery.txt
└── README.md
```

---

## ✨ Key Features

* **Large-Scale Data Handling**: Efficiently decompresses and parses massive Zstandard (`.zst`) compressed Reddit archives.
* **Data Cleaning & Transformation**: A robust set of scripts to clean malformed JSON, select relevant fields, and normalize data for analysis.
* **Intelligent Data Chunking**: Tools to split enormous datasets into smaller, more manageable files to avoid memory issues and enable parallel processing.
* **Graph Database Integration**: A powerful module (`n4j.py`) to map Reddit data (comments, posts, users) into a Neo4j graph, establishing nodes and relationships like `REPLIES_TO` and `BELONGS_TO`.
* **Aggregate Analysis**: Includes a Google BigQuery SQL script to generate high-level monthly statistics on subreddit activity.

---

## 🛠️ The Workflow Pipeline

The project follows a logical four-step pipeline from raw data to insightful analysis.

### 1. Data Acquisition
There are two primary sources of data for this project:
* **Aggregated Statistics**: The `SC_Bigquery.txt` file contains a SQL query to run on Google BigQuery's public Reddit dataset. This generates the `reddit_monthly_processed.csv` file, which provides a high-level overview of activity in subreddits like `r/politics`, `r/programming`, and `r/business`.
* **Raw Dumps**: The core of the project processes raw data dumps from Reddit, which are typically available as large, compressed `.zst` files containing individual comments or submissions.

### 2. Preprocessing (`preproc/`)
This is the most critical stage, where raw, messy data is made clean and structured. The scripts in the `preproc/` folder work in concert:
1.  **Decompress**: `processer.py` or `forjson.py` read a `.zst` archive.
2.  **Clean**: `json_clean.py` can be used to strip away unnecessary fields, reducing the data's footprint.
3.  **Split**: `splitter.py` or `text_to_json.py` break the massive stream of JSON objects into smaller files.
4.  **Format**: `correction.py` can consolidate JSON lines back into a valid array, and `numofobj.py` can convert the final JSON files into a CSV.

### 3. Graph Ingestion (`n4j.py`)
Once the data is clean, `n4j.py` takes over. This script connects to a Neo4j instance and performs the following:
* **Defines Schema**: Sets up database constraints and indexes for `Comment` and `Post` nodes to ensure data integrity and query performance.
* **Creates Nodes & Relationships**: It iterates through the processed data files, creating nodes for each comment and post, and establishing relationships between them (e.g., a comment `REPLIES_TO` another comment, or a comment `BELONGS_TO` a post).

### 4. Analysis & Querying (`n4j.py`)
With the data loaded into Neo4j, the graph can be queried to uncover interesting patterns. `n4j.py` includes functions to:
* Retrieve entire comment threads.
* Find all comments made by a specific user.
* Identify top posts based on comment activity.

[Image of a Neo4j graph database visualization]

---

## ⚙️ Core Components Breakdown

### `preproc/` Scripts

This subfolder is the workhorse of the data preparation stage.

| File Name | Primary Functionality | Input Formats | Output Formats |
| :--- | :--- | :--- | :--- |
| **`processer.py`** | Decompress `.zst` files, filter by date | ZST | ZST, TXT, CSV |
| **`forjson.py`** | Decompress `.zst`, output raw JSON lines | ZST | TXT (JSON lines) |
| **`json_clean.py`** | Clean JSON objects by keeping specific fields | JSON (file/folder) | JSON (cleaned) |
| **`splitter.py`** | Split large JSON array into multiple files | JSON (single array) | JSON (multiple files) |
| **`text_to_json.py`** | Split large text file of JSON lines into files | TXT (JSON lines) | JSON (multiple files)|
| **`correction.py`**| Consolidate JSON lines into a single JSON array| TXT (JSON lines) | JSON (minified array)|
| **`extractor.py`** | Extract JSON objects from log files | Log files (TXT) | JSON (array) |
| **`numofobj.py`** | Combine multiple JSON files and convert to CSV | JSON (multiple files)| CSV |

### `n4j.py` - The Neo4j Connector

This is the bridge between your processed data and the graph database. It uses the official Neo4j Python driver to manage the connection, define the data model (nodes and relationships), and handle the loading and querying