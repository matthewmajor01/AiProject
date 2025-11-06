# main.py
import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import function schemas
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

load_dotenv()


# ------------------------------
# CLI argument parsing
# ------------------------------
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simple CLI AI coding agent")
    parser.add_argument("prompt", help='Your prompt, e.g. "list the files in calculator/"')
    parser.add_argument("--verbose", action="store_true", help="Print extra diagnostics")
    return parser.parse_args()


# ------------------------------
# Main program
# ------------------------------
def main() -> None:
    # Load and validate API key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment.")
        sys.exit(1)

    # Initialize the Gemini client
    client = genai.Client(api_key=api_key)

    # Updated, stronger system prompt
    system_prompt = """
You are a helpful AI coding agent that can directly interact with the local codebase using the provided tools.

Your goal is to autonomously fulfill the user's request by reasoning through multiple tool calls if necessary.
You must:
- Always use the tools provided to gather context (e.g. list files, read code) before answering.
- NEVER ask the user for clarification or additional details unless absolutely no tool can help.
- Assume the user is referring to the code in the current working directory.
- Always use relative paths.
- Stop only when you have completed the user's request and can confidently explain or return the final result.
"""

    # Combine all available function schemas
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    # Parse CLI arguments
    args = parse_args()
    if not args.prompt.strip():
        print("Error: prompt cannot be empty.")
        sys.exit(1)

    if args.verbose:
        print(f"User prompt: {args.prompt}")

    # Initialize message history with forcing instruction
    messages = [
        types.Content(
            role="user",
            parts=[
                types.Part(
                    text=f"Please fulfill this request by calling the appropriate tools as needed:\n{args.prompt}"
                )
            ],
        )
    ]

    # Begin feedback loop
    for step in range(20):
        try:
            # Generate a model response based on current conversation
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                ),
            )

            # Add the model's content (what it "said" or "decided") to the conversation
            if getattr(response, "candidates", None):
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)

            # Handle any tool calls from the model
            if getattr(response, "function_calls", None):
                for func_call in response.function_calls:
                    if args.verbose:
                        print(f"- Calling function: {func_call.name}")
                    else:
                        print(f"- Calling function: {func_call.name}")

                    # Execute the tool call
                    tool_response = call_function(func_call, verbose=args.verbose)

                    # Validate function response
                    if not getattr(tool_response.parts[0], "function_response", None):
                        print("Fatal: no function_response returned")
                        sys.exit(1)

                    # Add tool output as the next user message
                    messages.append(
                        types.Content(
                            role="user",
                            parts=[tool_response.parts[0]],
                        )
                    )

            else:
                # If no more function calls, print final result and exit
                print("Final response:")
                print(response.text or "No response text received.")
                break

        except Exception as e:
            print(f"Error during iteration {step + 1}: {e}")
            break

    else:
        print("Max iterations (20) reached without completion.")

    # Verbose mode: print token usage if available
    if args.verbose and getattr(response, "usage_metadata", None):
        meta = response.usage_metadata
        if getattr(meta, "prompt_token_count", None) is not None:
            print(f"Prompt tokens: {meta.prompt_token_count}")
        if getattr(meta, "candidates_token_count", None) is not None:
            print(f"Response tokens: {meta.candidates_token_count}")


if __name__ == "__main__":
    main()

