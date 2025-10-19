import os
import sys

from google.genai import types
from dotenv import load_dotenv
from google import genai

from functions.call_function import call_function
from functions.get_files_info import schema_get_files_info
from functions.get_files_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

The working directory you are given is a python package called 'calculator'.
"""

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

def main(prompt: str, verbose: bool = False):
    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]
    if verbose:
        print(f"User prompt: {prompt}")
    client = genai.Client(api_key=api_key)

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )
        # if response.text:
        #     print(response.text)
        #     break

        for candidate in response.candidates:
            messages.append(candidate.content)

        for function_call_part in (response.function_calls or []):
            result = call_function(function_call_part, verbose=verbose)
            try:
                function_response = result.parts[0].function_response.response

            except Exception as e:
                raise Exception("fatal error") from e

            if verbose:
                print(f"-> {function_response}")

            messages.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=str(function_response))],
                )
            )

        if not response.function_calls:
            print(response.text)
            break

        if verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <prompt>")
        sys.exit(1)

    verbose = "--verbose" in sys.argv
    if "--verbose" in sys.argv:
        sys.argv.remove("--verbose")

    _, prompt = sys.argv
    main(prompt, verbose)
