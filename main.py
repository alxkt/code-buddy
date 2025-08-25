import os
import sys
import argparse
from dotenv import load_dotenv
import time
from google import genai
from google.genai import types
import httpx

from functions.get_files_info import schema_get_files_info

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def get_response(client, messages, available_functions, system_prompt, max_retries=5, retries=0):
    try:
        response = client.models.generate_content(
            model='gemini-2.0-flash-001', 
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
        )
        return response
    except httpx.ConnectError:
        if retries >= max_retries:
            print("Error: Connection to the API failed after multiple attempts.", file=sys.stderr)
            sys.exit(1)
        retries += 1
        print(f'Error: Connection to the API failed. This may be a problem with the API or your network connection. Retrying ({retries})...', file=sys.stderr)
        time.sleep(5)
        return get_response(client, messages, available_functions, system_prompt, max_retries, retries)

def main():
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
    
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
        ]
    )

    parser = argparse.ArgumentParser(description='An AI coding agent')
    parser.add_argument('prompt', type=str, help='The prompt to send to the AI model')
    parser.add_argument('--verbose', action="store_true", help='Enable verbose output')
    args = parser.parse_args()
    user_prompt = args.prompt
    verbose = args.verbose
    messages = [
        types.Content(role='user', parts=[types.Part(text=user_prompt)]),
    ]
    client = genai.Client(api_key=api_key)
    response = get_response(client, messages, available_functions, system_prompt, 10)
        
    if verbose:
        print('User prompt:\n', user_prompt)

    if response.function_calls != None:
        for function in response.function_calls:
            print(f'Calling function: {function.name}({function.args})')
    else:
        print('Response:\n', response.text)

    if verbose:
        print('Prompt tokens:', response.usage_metadata.prompt_token_count)
        print('Response tokens:', response.usage_metadata.candidates_token_count)

if __name__ == "__main__":
    main()
