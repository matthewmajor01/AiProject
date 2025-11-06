import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        wd_abs = os.path.abspath(working_directory)
        target_abs = os.path.abspath(os.path.join(wd_abs, directory))

        if os.path.commonpath([wd_abs, target_abs]) != wd_abs:
            return f'Error: "{directory}" is outside the working directory'

        if not os.path.isdir(target_abs):
            return f'Error: "{directory}" is not a directory'

        entries = []
        for name in os.listdir(target_abs):
            path = os.path.join(target_abs, name)
            try:
                size = os.path.getsize(path)
                is_dir = os.path.isdir(path)
                entries.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")
            except Exception as e:
                return f"Error: {e}"

        return "\n".join(entries)
    except Exception as e:
        return f"Error: {e}"