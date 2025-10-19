import os.path
import sys
from pathlib import Path
import subprocess as sp

from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    args = args or []
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not full_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    if Path(full_path).suffix != '.py':
        return f'Error: "{file_path}" is not a Python file.'

    try:
        process = sp.run(
            [sys.executable, full_path, *args],
            timeout=30,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=working_directory,
        )
    except Exception as e:
        return f"Error: executing Python file: {e}"

    msg = f"STDOUT: {process.stdout}]\nSTDERR: {process.stderr}"
    if process.returncode != 0:
        msg += f"\nProcess exited with code {process.returncode}"

    if not process.stdout and not process.stderr:
        return "No output produced."

    return msg

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file with sys.executable, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the python file, relative to the working directory.",
            ),
        },
    ),
)
