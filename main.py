import os
import sys
import argparse
import random
from dotenv import load_dotenv
import time
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError
import httpx

from functions.get_files_info import schema_get_files_info, get_files_info
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def _sleep_backoff(attempt, base=0.5, cap=10.0):
    delay = min(cap, base * 2 ** attempt)
    time.sleep(random.random() * delay)

def get_response(client, messages, available_functions, system_prompt, max_retries=5, retries=0):
    try:
        response = client.models.generate_content(
            model='gemini-2.0-flash-001', 
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
        )
        return response
    except (httpx.ConnectError, ServerError, ClientError):
        if retries >= max_retries:
            print("Error: Connection to the API failed after multiple attempts.", file=sys.stderr)
            sys.exit(1)
        retries += 1
        print(f'Error: Connection to the API failed. This may be a problem with the API or your network connection. Retrying ({retries})...', file=sys.stderr)
        time.sleep(5)
        return get_response(client, messages, available_functions, system_prompt, max_retries, retries)

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = function_call_part.args
    available_functions = {
        "get_files_info": get_files_info,
        "run_python_file": run_python_file,
        "get_file_content": get_file_content,
        "write_file": write_file,
    }

    if verbose:
        argument_string = 'working_directory="./calculator"'
        for arg_name, arg_value in function_args.items():
            argument_string += f', {arg_name}="{arg_value}"'

        print(f'Calling function: {function_name}({argument_string})')
    else:
        print(f' - Calling function: {function_name}')

    if function_name not in available_functions:
        return types.Content(
            role='tool',
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f'Unknown function: {function_name}'},
                )
            ],
        )

    calling_function = available_functions[function_name]

    function_result = calling_function(working_directory="./calculator", **function_args)

    return types.Content(
        role='tool',
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ]
    )

def main():
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Run a Python file
- Read a file's contents
- Write to a file

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
Do your best to perform your operation! Don't ask any follow up questions.
"""
    
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_run_python_file,
            schema_get_file_content,
            schema_write_file,
        ]
    )

    parser = argparse.ArgumentParser(description='An AI coding agent')
    parser.add_argument('prompt', type=str, help='The prompt to send to the AI model')
    parser.add_argument('--verbose', action="store_true", help='Enable verbose output')
    args = parser.parse_args()
    user_prompt = args.prompt
    verbose = args.verbose
    if verbose: print('User prompt:\n', user_prompt)
    messages = [
        types.Content(role='user', parts=[types.Part(text=user_prompt)]),
    ]
    client = genai.Client(api_key=api_key)

    while True:
        response = get_response(client, messages, available_functions, system_prompt, 20)
        messages.append(response.candidates[0].content)
        if verbose: print(content_text(response.candidates[0].content))
        if response.function_calls != None:
            tool_parts = []
            # print("model calls:", len(response.function_calls))
            for function in response.function_calls:
                function_call_result = call_function(function, verbose)
                if function_call_result.parts[0].function_response.response == None:
                    raise ValueError(f"Tried to call available function {function.name} and failed.")
                if verbose:
                    print(f'-> {function_call_result.parts[0].function_response.response}')
                tool_parts.extend(function_call_result.parts)
            # print("tool parts:", len(tool_parts))
            messages.append(
                types.Content(role='tool', parts=tool_parts)
            )
            
        else:
            print('Response:\n', response.text)
            break

    if verbose:
        print('Prompt tokens:', response.usage_metadata.prompt_token_count)
        print('Response tokens:', response.usage_metadata.candidates_token_count)

def content_text(content: types.Content) -> str:
    return "".join(part.text for part in content.parts if getattr(part, "text", None))

if __name__ == "__main__":
    main()
