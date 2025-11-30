import os

from functions.config import max_chars


def get_file_content(working_directory, file_path):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        absfilepath = os.path.abspath(os.path.join(abs_working_directory, file_path))
        if not absfilepath.startswith(abs_working_directory):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(absfilepath):
            return f'Error: File not found or is not a regular file "{file_path}"'

        with open(absfilepath, "r") as fs:
            content = fs.read(max_chars)
            if os.path.getsize(absfilepath) > max_chars:
                return f"{content[0:max_chars]}[...File {file_path} truncated at 10000 characters]"
            return content
    except Exception as e:
        return f"Error: {e}"
