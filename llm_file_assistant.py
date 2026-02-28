import os
import google.genai as genai  # Updated import
import dotenv
from fs_tools import read_file, list_files, write_file, search_in_file

# Load environment variables from .env file
dotenv.load_dotenv()

# Load Gemini API key from environment variable
gemini_api_key = os.getenv("GEMINI_API_KEY")

# --- Helper: Gemini LLM call ---
def call_llm(prompt, model=None, max_tokens=256):
    client = genai.Client(api_key=gemini_api_key)

    models = client.models.list()

    # Try to use the first model that has 'generateContent' in its __dict__['supported_actions']
    for m in models:
        actions = m.__dict__.get('supported_actions', [])
        if 'generateContent' in actions:
            model_name = m.name
            break
    else:
        raise Exception("No Gemini model supports generateContent.")
    response = client.models.generate_content(model=model_name, contents=prompt)
    if hasattr(response, 'candidates') and response.candidates:
        candidate = response.candidates[0]
        if hasattr(candidate, 'text'):
            return candidate.text.strip()
        elif hasattr(candidate, 'content'):
            content = candidate.content
            if hasattr(content, 'parts') and content.parts:
                # Concatenate all parts as text
                return '\n'.join(str(p) for p in content.parts)
            else:
                return str(content)
        else:
            return str(candidate)
    elif hasattr(response, 'text'):
        return response.text.strip()
    elif hasattr(response, 'content'):
        content = response.content
        if hasattr(content, 'parts') and content.parts:
            return '\n'.join(str(p) for p in content.parts)
        else:
            return str(content)
    else:
        return str(response)

# --- Main Query Handler ---
def handle_query(query: str, resumes_folder: str = "resumes"):
    query_lower = query.lower()
    
    # 1. Read all resumes in the resumes folder
    if "read all resumes" in query_lower:
        files = list_files(resumes_folder)
        results = []
        for f in files:
            file_data = read_file(f["path"])
            results.append({"file": f["name"], "content": file_data["content"][:500]})
        return results
    
    # 2. Find resumes mentioning a keyword (e.g., Python experience)
    elif "find resumes mentioning" in query_lower:
        keyword = query.split("mentioning",1)[-1].strip().strip('"')
        files = list_files(resumes_folder)
        matches = []
        for f in files:
            search_result = search_in_file(f["path"], keyword)
            if search_result["match_count"] > 0:
                matches.append({"file": f["name"], "matches": search_result["matches"]})
        return matches
    
    # 3. Create a summary file for a specific resume
    elif "create a summary file for" in query_lower:
        # Extract filename
        parts = query_lower.split("for")
        if len(parts) < 2:
            return {"error": "No filename specified."}
        filename = parts[-1].strip().replace('"','')
        filepath = os.path.join(resumes_folder, filename)
        file_data = read_file(filepath)
        if not file_data["success"]:
            return {"error": file_data["error"]}
        # Summarize with LLM
        summary_prompt = f"Summarize the following resume:\n\n{file_data['content'][:3000]}"
        summary = call_llm(summary_prompt, max_tokens=256)
        # Write summary to file
        summary_filename = f"summary_{filename}.txt"
        summary_path = os.path.join(resumes_folder, summary_filename)
        write_result = write_file(summary_path, summary)
        return {"summary_file": summary_path, "summary": summary, "write_result": write_result}
    
    # 4. Generic summarization query (e.g., 'Summarize the content of resume_john_doe.txt')
    elif "summarize" in query_lower:
        # Try to extract filename from query
        import re
        match = re.search(r"summarize(?: the content of)? ([\w_.-]+)", query_lower)
        if match:
            filename = match.group(1)
            filepath = os.path.join(resumes_folder, filename)
            file_data = read_file(filepath)
            if not file_data["success"]:
                return {"error": file_data["error"]}
            summary_prompt = f"Summarize the following resume:\n\n{file_data['content'][:3000]}"
            summary = call_llm(summary_prompt, max_tokens=256)
            return {"summary": summary}
        else:
            return {"error": "Could not extract filename for summarization."}
    
    else:
        return {"error": "Query not recognized. Try: 'Read all resumes', 'Find resumes mentioning ...', or 'Create a summary file for ...'"}

# --- CLI for testing ---
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python llm_file_assistant.py '<your query>' [resumes_folder]")
        exit(1)
    query = sys.argv[1]
    resumes_folder = sys.argv[2] if len(sys.argv) > 2 else "resumes"
    result = handle_query(query, resumes_folder)
    print(result)
