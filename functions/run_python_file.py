import os
import subprocess


def run_python_file(working_directory, file_path, args=[]):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        absfilepath = os.path.abspath(os.path.join(abs_working_directory, file_path))
        if not absfilepath.startswith(abs_working_directory):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(absfilepath):
            return f'Error: File "{file_path}" not found.'
        if not absfilepath.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        result = subprocess.run(
            ["python", file_path, *args],
            cwd=abs_working_directory,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = []
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDOUT:\n{result.stderr}")
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        return "\n".join(output) if len(output) > 0 else "No output produced."
    except Exception as e:
        return f"Error: {e}"
