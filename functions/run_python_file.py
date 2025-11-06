import os
import subprocess
import sys

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a Python file, optionally with arguments.",
    parameters={
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path of the Python file to run.",
            },
            "args": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional command-line arguments.",
            },
        },
        "required": ["file_path"],
    },
)


def run_python_file(working_directory, file_path, args=[]):
    try:
        # Get absolute paths for the working directory and target file
        wd_abs = os.path.abspath(working_directory)
        target_abs = os.path.abspath(os.path.join(wd_abs, file_path))

        # Prevent access to files outside the allowed working directory
        if os.path.commonpath([wd_abs, target_abs]) != wd_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # Check if the file actually exists
        if not os.path.exists(target_abs):
            return f'Error: File "{file_path}" not found.'

        # Ensure the target file is a Python script
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # Build the command to run the Python file, including any additional arguments
        cmd = [sys.executable, file_path] + list(args)

        # Execute the Python file with subprocess, capturing stdout/stderr and enforcing a timeout
        completed = subprocess.run(
            cmd,
            cwd=wd_abs,              # Run inside the working directory
            capture_output=True,     # Capture both stdout and stderr
            text=True,               # Return output as text instead of bytes
            timeout=30,              # Prevent long-running or infinite processes
        )

        # Strip trailing whitespace from stdout and stderr
        stdout = completed.stdout.strip()
        stderr = completed.stderr.strip()

        # Collect all relevant output parts
        parts = []
        if stdout:
            parts.append(f"STDOUT:\n{stdout}")
        if stderr:
            parts.append(f"STDERR:\n{stderr}")
        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")

        # If nothing was produced by the process
        if not parts:
            return "No output produced."

        # Return the formatted output
        return "\n".join(parts)

    # Handle any unexpected exceptions and return an error message
    except Exception as e:
        return f"Error: executing Python file: {e}"
