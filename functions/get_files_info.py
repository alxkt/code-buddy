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

def get_files_info(working_directory, directory="."):
    # Resolve both paths to be absolute to prevent ValueErrors
    abs_working_dir = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(abs_working_dir, directory))

    # validate that the absolute path stays within the working directory
    if not os.path.commonpath([full_path, abs_working_dir]) == abs_working_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    try:
        # ensure that the directory argument is a directory
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'

        if directory != ".":
            result = f"Result for '{directory}' directory:"
        else:
            result = "Result for current directory:"
        directory_contents = os.listdir(full_path)

        # iterate through directory_contents and get file info
        for item in directory_contents:
            item_path = os.path.join(full_path, item)
            try:
                file_size = os.path.getsize(item_path)
                if os.path.isdir(item_path):
                    result += "\n"
                    result += f' - {item}: file_size={file_size} bytes, is_dir=True'
                else:
                    result += "\n"
                    result += f' - {item}: file_size={file_size} bytes, is_dir=False'
            except OSError as e:
                return f'Error: Unable to access "{item}": {e}'
        return result
    except FileNotFoundError:
        return f'Error: Directory "{directory}" not found'
    except PermissionError:
        return f'Error: Permission denied to access "{directory}"'
    except Exception as e:
        return f'Error: {e}'