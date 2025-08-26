import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run the specified file given the path relative to the working directory and arguments if provided. If arguments are not provided, simply run the file without any arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to run.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="An optional list of arguments to pass to the Python file.",
            ),
        },
        required= ["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

    # validate that the absolute path stays within the working directory
    if not os.path.commonpath([full_path, abs_working_dir]) == abs_working_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    # validate that the file_path exists
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found'

    # validate that the file ends in .py
    if not full_path.endswith('.py'):
        return f'Error: File "{file_path}" is not a Python file'

    try:
        completed_process = subprocess.run(
            ['python', full_path] + args,
            capture_output=True,
            text=True,
            check=True,
            timeout=30
        )
        stdout = completed_process.stdout.strip()
        if stdout == "":
            stdout = "No output produced."
        stderr = completed_process.stderr.strip()
        result = f'STDOUT: {stdout}\nSTDERR: {stderr}' 
        if completed_process.returncode != 0:
            result += f'\nProcess exited with code {completed_process.returncode}'
        return result

    except subprocess.TimeoutExpired:
        return 'Error: Execution timed out after 30 seconds.'
    except subprocess.CalledProcessError as e:
        return f'Error: executing Python file: {e.stderr}'