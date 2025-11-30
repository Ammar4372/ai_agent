import os


def write_file(working_directory, file_path, content):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        absfilepath = os.path.abspath(os.path.join(abs_working_directory, file_path))
        if not absfilepath.startswith(abs_working_directory):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        dir = os.path.dirname(absfilepath)
        if not os.path.exists(dir):
            os.makedirs(dir)
        with open(absfilepath, "w+") as fs:
            fs.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return f"Error: {e}"
