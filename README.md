# LLM-Powered File System Assistant

A Python project that integrates file system tools with an LLM (Google Gemini GPT) to automate resume search, reading, and summarization tasks.

## Features
- Read and extract content from PDF, TXT, and DOCX files
- List files in a directory with metadata
- Write content to files (auto-creates directories)
- Search for keywords in files with context
- Integrate with Gemini GPT for summarization and intelligent queries
- Example queries: read all resumes, find resumes mentioning a skill, create a summary file for a resume

## Setup Instructions

### 1. Clone the Repository
```sh
git clone <your-repo-url>
cd LLM-Powered-File-System-Assistant
```

### 2. Install Dependencies
It is recommended to use a virtual environment:
```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Set Up OpenAI API Key
Export your OpenAI API key as an environment variable:
```sh
export GEMINI_API_KEY=sk-...
```

### 4. (Optional) Add/Modify Resume Files
Sample resumes are provided in the `resumes/` folder. You can add your own `.txt`, `.pdf`, or `.docx` files.

## Usage

### Command Line Interface
Run the assistant with a query:
```sh
python3 llm_file_assistant.py "<your query>" [resumes_folder]
```
- `resumes_folder` defaults to `resumes` if not specified.

#### Example Queries
- `python3 llm_file_assistant.py "Read all resumes in the resumes folder"`
- `python3 llm_file_assistant.py "Find resumes mentioning Python experience"`
- `python3 llm_file_assistant.py "Create a summary file for resume_john_doe.txt"`

### Output
- For reading/searching, results are printed to the console.
- For summarization, a summary file is created in the resumes folder (e.g., `summary_resume_john_doe.txt`).

### Sample Queries for Each Tool

#### LLM File Assistant (Python)
- **Read all resumes:**
  ```sh
  python3 llm_file_assistant.py "Read all resumes"
  ```
- **Find resumes mentioning a skill:**
  ```sh
  python3 llm_file_assistant.py "Find resumes mentioning Python"
  ```
- **Summarize a specific resume:**
  ```sh
  python3 llm_file_assistant.py "Summarize the content of resume_john_doe.txt"
  ```
- **Create a summary file for a resume:**
  ```sh
  python3 llm_file_assistant.py "Create a summary file for resume_john_doe.txt"
  ```

## Project Structure
```
fs_tools.py            # File system tools (read, write, list, search)
llm_file_assistant.py  # LLM integration and query handler
requirements.txt       # Python dependencies
resumes/               # Folder with sample resume files
```

## Requirements
- Python 3.8+
- OpenAI API key
