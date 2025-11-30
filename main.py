import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    if len(sys.argv) <= 1:
        print("Usage: uv run main.py <option> <prompt>")
        print("Example: uv run main.py Hi")
        exit(1)
    try:
        prompt = sys.argv[1] if sys.argv[1] != "--verbose" else sys.argv[2]
        messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]
        system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
- Read file contents

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

- Execute Python files with optional arguments

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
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
        schema_get_file_content = types.FunctionDeclaration(
            name="get_file_content",
            description="Get the specified file content, contrained to the working directory.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="The file to get content of, relative to the working directory.",
                    )
                },
            ),
        )
        schema_write_file = types.FunctionDeclaration(
            name="write_file",
            description="Write the given content to specified file, contrained to the working directory.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="The file to write content to, relative to the working directory.",
                    ),
                    "content": types.Schema(
                        type=types.Type.STRING,
                        description="The content to write to a specified file, relative to the working directory.",
                    ),
                },
            ),
        )
        schema_run_python_file = types.FunctionDeclaration(
            name="run_python_file",
            description="run the specified python file, contrained to the working directory.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "file_path": types.Schema(
                        type=types.Type.STRING,
                        description="The specified python file to run, relative to the working directory.",
                    )
                },
            ),
        )
        available_functions = types.Tool(
            function_declarations=[
                schema_get_files_info,
                schema_get_file_content,
                schema_write_file,
                schema_run_python_file,
            ]
        )
        for _ in range(20):
            resp = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt, tools=[available_functions]
                ),
            )
            verbose = len(sys.argv) == 3 and (
                sys.argv[2] == "--verbose" or sys.argv[1] == "--verbose"
            )
            if resp.candidates:
                for cantidate in resp.candidates:
                    if cantidate.content:
                        messages.append(cantidate.content)
                if not resp.function_calls:
                    print(resp.text)
                    break
                for function_call in resp.function_calls:
                    result = call_function(function_call, verbose)
                    if result.parts and result.parts[0].function_response:
                        messages.append(types.Content(role="user", parts=result.parts))

                        if verbose:
                            print(f"-> {result.parts[0].function_response.response}")
                    else:
                        raise Exception(
                            f"no response from calling function {function_call.name}"
                        )
            if verbose:
                if resp.usage_metadata:
                    print(f"Prompt tokens: {resp.usage_metadata.prompt_token_count}")
                    print(
                        f"Response tokens: {resp.usage_metadata.candidates_token_count}"
                    )
    except Exception as e:
        print(f"Error: {e}")
        exit(1)


def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    functionsDict = {
        "get_files_info": get_files_info,
        "write_file": write_file,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
    }
    if function_call_part.name in functionsDict:
        result = functionsDict[function_call_part.name](
            "calculator", **function_call_part.args
        )
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"result": result},
                )
            ],
        )
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )


if "__main__" in __name__:
    main()
