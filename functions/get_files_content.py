import os
from pathlib import Path

from google.genai import types

from config import FILE_CHARACTER_LIMIT


def get_file_content(working_directory, file_path):
    file_path = os.path.join(working_directory, file_path)
    if not os.path.abspath(file_path).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    file_path = Path(file_path)
    if not file_path.is_file():
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        content = file_path.read_text("utf-8")
    except Exception as e:
        return f'Error: "{file_path}" is not a regular file: {e}'

    if len(content) > FILE_CHARACTER_LIMIT:
        msg = f'[...File "{file_path}" truncated at {FILE_CHARACTER_LIMIT} characters]'
        content = content[:FILE_CHARACTER_LIMIT] + msg

    return content

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the contents of the specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to get the contents of, relative to the working directory.",
            ),
        },
    ),
)
