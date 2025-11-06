import os
from config import MAX_FILE_CHARS

from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the contents of a file.",
    parameters={
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path of the file to read.",
            },
        },
        "required": ["file_path"],
    },
)


def get_file_content(working_directory, file_path):
    try:
        wd_abs = os.path.abspath(working_directory)
        target_abs = os.path.abspath(os.path.join(wd_abs, file_path))

        if not target_abs.startswith(wd_abs + os.sep):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_abs):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_abs, "r") as f:
            content = f.read(MAX_FILE_CHARS + 1)

        if len(content) > MAX_FILE_CHARS:
            content = content[:MAX_FILE_CHARS] + f'[...File "{file_path}" truncated at {MAX_FILE_CHARS} characters]'

        return content
    except Exception as e:
        return f"Error: {e}"