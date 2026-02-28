"""
File System Tools Module
Provides utilities for reading, writing, listing, and searching files.
Supports multiple file formats: PDF, TXT, DOCX
"""

import warnings
warnings.filterwarnings("ignore")
try:
    import urllib3
    urllib3.disable_warnings()
except ImportError:
    pass

import os
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import PyPDF2
from docx import Document


def read_file(filepath: str) -> Dict[str, Any]:
    """
    Read resume files (PDF, TXT, DOCX) and extract text content.
    
    Args:
        filepath (str): Path to the file to read
        
    Returns:
        dict: Structured response with:
            - success (bool): Whether the read was successful
            - content (str): Extracted text content
            - file_type (str): Type of file (pdf, txt, docx)
            - file_size (int): Size in bytes
            - modified_date (str): Last modified datetime
            - error (str): Error message if failed
    """
    response = {
        "success": False,
        "content": "",
        "file_type": None,
        "file_size": 0,
        "modified_date": None,
        "error": None
    }
    
    try:
        # Check if file exists
        if not os.path.exists(filepath):
            response["error"] = f"File not found: {filepath}"
            return response
        
        # Get file metadata
        file_stats = os.stat(filepath)
        response["file_size"] = file_stats.st_size
        response["modified_date"] = datetime.fromtimestamp(
            file_stats.st_mtime
        ).isoformat()
        
        # Determine file type and read accordingly
        file_extension = Path(filepath).suffix.lower()
        
        if file_extension == ".pdf":
            response["file_type"] = "pdf"
            response["content"] = _read_pdf(filepath)
            response["success"] = True
            
        elif file_extension == ".txt":
            response["file_type"] = "txt"
            with open(filepath, "r", encoding="utf-8") as f:
                response["content"] = f.read()
            response["success"] = True
            
        elif file_extension == ".docx":
            response["file_type"] = "docx"
            response["content"] = _read_docx(filepath)
            response["success"] = True
            
        else:
            response["error"] = f"Unsupported file type: {file_extension}"
            response["file_type"] = file_extension
            
    except PermissionError:
        response["error"] = f"Permission denied: {filepath}"
    except Exception as e:
        response["error"] = f"Error reading file: {str(e)}"
    
    result = response
    if result["success"]:
        print("\n==============\n")
        print(f"\033[1mRead File: {filepath}\033[0m\nType: {result['file_type']} | Size: {result['file_size']} bytes | Modified: {result['modified_date']}\n---\n{result['content'][:300]}{'...' if len(result['content']) > 300 else ''}\n")
    else:
        print("\n==============\n")
        print(f"\033[1mError reading file: {filepath}\033[0m\n{result['error']}\n")
    # return result


def _read_pdf(filepath: str) -> str:
    """
    Helper function to extract text from PDF files.
    
    Args:
        filepath (str): Path to PDF file
        
    Returns:
        str: Extracted text content
    """
    text = ""
    try:
        with open(filepath, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text()
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")
    
    # return text


def _read_docx(filepath: str) -> str:
    """
    Helper function to extract text from DOCX files.
    
    Args:
        filepath (str): Path to DOCX file
        
    Returns:
        str: Extracted text content
    """
    text = ""
    try:
        doc = Document(filepath)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
    except Exception as e:
        raise Exception(f"Error reading DOCX: {str(e)}")
    
    # return text


def list_files(directory: str, extension: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    List all files in a directory with optional filtering by extension.
    
    Args:
        directory (str): Path to the directory
        extension (str, optional): Filter by file extension (e.g., '.pdf', '.txt')
        
    Returns:
        list: List of file metadata dictionaries with:
            - name (str): Filename
            - path (str): Full file path
            - size (int): File size in bytes
            - modified_date (str): Last modified datetime
            - extension (str): File extension
    """
    files_list = []
    
    try:
        # Check if directory exists
        if not os.path.isdir(directory):
            return []
        
        # List all files in directory
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            
            # Skip directories
            if os.path.isdir(filepath):
                continue
            
            # Filter by extension if specified
            if extension:
                file_ext = Path(filename).suffix.lower()
                if file_ext != extension.lower():
                    continue
            
            # Get file metadata
            try:
                file_stats = os.stat(filepath)
                files_list.append({
                    "name": filename,
                    "path": filepath,
                    "size": file_stats.st_size,
                    "modified_date": datetime.fromtimestamp(
                        file_stats.st_mtime
                    ).isoformat(),
                    "extension": Path(filename).suffix.lower()
                })
            except OSError:
                continue
        
        # Sort by modification date (most recent first)
        files_list.sort(key=lambda x: x["modified_date"], reverse=True)
        
        # Print formatted output
        if files_list:
            print("\n==============\n")
            print(f"\033[1mFiles in directory:\033[0m")
            for f in files_list:
                print(f"  - \033[1m{f['name']}\033[0m | Size: {f['size']} bytes | Modified: {f['modified_date']} | Ext: {f['extension']}")
        else:
            print("\n\033[1mNo files found.\033[0m")
        
    except Exception as e:
        print(f"Error listing files: {str(e)}")
    
    # return files_list


def write_file(filepath: str, content: str) -> Dict[str, Any]:
    """
    Write content to file and create directories if needed.
    
    Args:
        filepath (str): Path to the file to write
        content (str): Content to write
        
    Returns:
        dict: Response with:
            - success (bool): Whether the write was successful
            - filepath (str): Path to the written file
            - file_size (int): Size of written file in bytes
            - created_date (str): Timestamp of creation/write
            - error (str): Error message if failed
    """
    response = {
        "success": False,
        "filepath": filepath,
        "file_size": 0,
        "created_date": None,
        "error": None
    }
    
    try:
        # Create parent directories if they don't exist
        parent_dir = os.path.dirname(filepath)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)
        
        # Write content to file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Get file metadata
        file_stats = os.stat(filepath)
        response["success"] = True
        response["file_size"] = file_stats.st_size
        response["created_date"] = datetime.fromtimestamp(
            file_stats.st_mtime
        ).isoformat()
        
    except PermissionError:
        response["error"] = f"Permission denied: {filepath}"
    except Exception as e:
        response["error"] = f"Error writing file: {str(e)}"
    
    result = response
    if result["success"]:
        print("\n==============\n")
        print(f"\033[1mFile written successfully:\033[0m {filepath} | Size: {result['file_size']} bytes | Created: {result['created_date']}\n")
    else:
        print(f"\n\033[1mError writing file: {filepath}\033[0m\n{result['error']}\n")
    # return result


def search_in_file(filepath: str, keyword: str, context_lines: int = 2) -> Dict[str, Any]:
    """
    Search for keywords in file content (case-insensitive).
    
    Args:
        filepath (str): Path to the file to search
        keyword (str): Keyword to search for
        context_lines (int): Number of lines of context around matches (default: 2)
        
    Returns:
        dict: Response with:
            - success (bool): Whether the search was successful
            - keyword (str): The keyword searched
            - match_count (int): Number of matches found
            - matches (list): List of matches with context:
                - line_number (int): Line number of match (1-based)
                - match_text (str): The matched line(s)
                - context_before (list): Lines before the match
                - context_after (list): Lines after the match
            - error (str): Error message if failed
    """
    response = {
        "success": False,
        "keyword": keyword,
        "match_count": 0,
        "matches": [],
        "error": None
    }
    
    try:
        # Check if file exists
        if not os.path.exists(filepath):
            response["error"] = f"File not found: {filepath}"
            return response
        
        # Read file content
        file_result = read_file(filepath)
        if not file_result["success"]:
            response["error"] = file_result["error"]
            return response
        
        content = file_result["content"]
        lines = content.split("\n")
        
        # Search for keyword (case-insensitive)
        keyword_lower = keyword.lower()
        matches = []
        
        for line_num, line in enumerate(lines, 1):
            if keyword_lower in line.lower():
                # Calculate context range
                start_context = max(0, line_num - context_lines - 1)
                end_context = min(len(lines), line_num + context_lines)
                
                match = {
                    "line_number": line_num,
                    "match_text": line,
                    "context_before": lines[start_context:line_num - 1],
                    "context_after": lines[line_num:end_context]
                }
                matches.append(match)
        
        response["success"] = True
        response["match_count"] = len(matches)
        response["matches"] = matches
        
    except Exception as e:
        response["error"] = f"Error searching file: {str(e)}"
    
    result = response
    if result["success"]:
        print("\n==============\n")
        print(f"\033[1mSearch Results for '{keyword}' in {filepath}:\033[0m\nMatches found: {result['match_count']}")
        for m in result["matches"]:
            print(f"\n\033[1mLine {m['line_number']}\033[0m: {m['match_text']}")
            if m['context_before']:
                print(f"  Context before: {' | '.join(m['context_before'])}")
            if m['context_after']:
                print(f"  Context after: {' | '.join(m['context_after'])}")
    else:
        print(f"\n\033[1mError searching file: {filepath}\033[0m\n{result['error']}\n")
    # return result


# Example usage and testing
if __name__ == "__main__":
    # Test examples (uncomment to use)
    
    # Example 1: List files
    # files = list_files(".", extension=".txt")
    # print("Files found:", files)
    
    # Example 2: Write file
    # result = write_file("test.txt", "Hello, World!")
    # print("Write result:", result)
    
    # Example 3: Read file
    # result = read_file("test.txt")
    # print("Read result:", result)

    # Example 4: Search in file
    # result = search_in_file("./resumes/hello_world.txt", "world")
    # print("Search result:", result)
    pass
