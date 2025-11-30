import os


def get_files_info(working_directory: str, directory="."):
    abs_working_directory = os.path.abspath(working_directory)
    absdir = os.path.abspath(os.path.join(abs_working_directory, directory))
    if not absdir.startswith(abs_working_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(absdir):
        return f'Error: "{directory}" is not a directory'
    files_info = []
    for item in os.listdir(absdir):
        try:
            path = os.path.join(absdir, item)
            size = os.path.getsize(path)
            is_dir = os.path.isdir(path)
            files_info.append(f"- {item}: file_size={size} bytes, is_dir={is_dir}")
        except Exception as e:
            files_info.append(f"Error: {e}")
    return "\n".join(files_info)
