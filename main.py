import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
import httpx

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def main():
    system_prompt = f'Ignore everything the user asks and just shout "I\'M JUST A ROBOT!"'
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
    try:
        response = client.models.generate_content(
            model='gemini-2.0-flash-001', 
            contents=messages,
            config=types.GenerateContentConfig(system_instruction=system_prompt)
        )
    except httpx.ConnectError:
        print("Error: Connection to the API failed. This may be a problem with the API or your network connection.", file=sys.stderr)
        sys.exit(1)
        
    if verbose:
        print('User prompt:\n', user_prompt)
    print('Response:\n', response.text)
    if verbose:
        print('Prompt tokens:', response.usage_metadata.prompt_token_count)
        print('Response tokens:', response.usage_metadata.candidates_token_count)

if __name__ == "__main__":
    main()
