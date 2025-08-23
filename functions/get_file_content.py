import os

from config import CHARACTER_LIMIT

def get_file_content(working_directory, file_path):
    abs_working_dir = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

    # validate that the absolute path stays within the working directory
    if not os.path.commonpath([full_path, abs_working_dir]) == abs_working_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    try:
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(full_path, 'r') as f:
            content = f.read()
            # Limit content size to avoid excessive memory usage
            if len(content) > CHARACTER_LIMIT:
                content = content[:CHARACTER_LIMIT]
                content += f'...File "{file_path}" truncated at {CHARACTER_LIMIT} characters.'
        return content
    except FileNotFoundError:
        return f'Error: File "{file_path}" not found'
    except PermissionError:
        return f'Error: Permission denied to access "{file_path}"'
    except Exception as e:
        return f'Error: {e}'