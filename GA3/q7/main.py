import subprocess
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

# Initialize the FastAPI app
app = FastAPI()

# Configure CORS to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add Private Network header
@app.middleware("http")
async def add_pna_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response

@app.get("/task")
def run_cli_agent(q: str):
    """
    This endpoint takes a query 'q', passes it to Copilot CLI,
    and returns the agent's output.
    """
    import os
    import re
    
    agent_name = "copilot-cli"
    
    # Set working directory for copilot to create files
    work_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Build command as a string for shell=True on Windows
    command = f'copilot --allow-all-tools --add-dir "{work_dir}" -p "{q}"'

    try:
        # Execute the command and capture the output
        # Use shell=True for Windows compatibility
        # Use utf-8 encoding and ignore errors to handle special characters
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,  # Don't raise exception on non-zero exit
            timeout=120,
            shell=True,  # Added for Windows
            cwd=work_dir,  # Set working directory
            encoding='utf-8',  # Use UTF-8 encoding
            errors='replace'  # Replace invalid characters instead of failing
        )
        
        # Safely get output from stdout or stderr
        stdout = result.stdout or ""
        stderr = result.stderr or ""
        copilot_output = stdout.strip() if stdout.strip() else stderr.strip()
        
        # Try to find and run any Python file that was created
        # Look for patterns like "Create filename.py" or "Read filename.py"
        file_pattern = r'(?:Create|Read)\s+([^\s]+\.py)'
        matches = re.findall(file_pattern, copilot_output)
        
        agent_output = copilot_output
        
        # If a Python file was created/mentioned, try to run it
        if matches:
            # Get the last mentioned Python file
            python_file = matches[-1].replace('/', '\\')  # Convert to Windows path
            python_file_path = os.path.join(work_dir, os.path.basename(python_file))
            
            if os.path.exists(python_file_path):
                try:
                    # Run the Python file and capture its output
                    run_result = subprocess.run(
                        ['python', python_file_path],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        cwd=work_dir,
                        encoding='utf-8',
                        errors='replace'
                    )
                    
                    program_output = run_result.stdout.strip()
                    
                    # Combine copilot output with the actual program result
                    if program_output:
                        agent_output = f"{copilot_output}\n\nProgram Output:\n{program_output}"
                    
                except Exception as e:
                    agent_output = f"{copilot_output}\n\nError running program: {e}"
        
        # If command failed but we got output, still return it
        if result.returncode != 0 and not agent_output:
            agent_output = f"Command failed with exit code {result.returncode}"
            
    except subprocess.TimeoutExpired as e:
        agent_output = f"Error: Command timed out after 120 seconds"
    except FileNotFoundError as e:
        agent_output = f"Error: 'copilot' command not found. Make sure it's installed and in your PATH. {e}"

    # Structure the response
    response_data = {
        "task": q,
        "agent": agent_name,
        "output": agent_output,
        "email": "23f2005444@ds.study.iitm.ac.in",
    }

    return response_data

@app.get("/")
def read_root():
    return {"message": "CLI Agent API is running locally. Use the /task endpoint."}