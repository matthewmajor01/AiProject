import os
from google.genai import types

# Import your real function implementations
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


def call_function(function_call_part, verbose=False):
    """
    Executes the function specified by the AI model's function call response.
    This acts as the 'dispatcher' that links the model's tool usage to your actual Python functions.
    """

    function_name = function_call_part.name
    function_args = function_call_part.args

    # Optional debugging info
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f"- Calling function: {function_name}")

    # Always inject the working directory so tools operate safely
    function_args["working_directory"] = "./calculator"

    # Map the function names used by the AI to your actual Python functions
    functions_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,          # Alias to match AI output
        "run_python_file": run_python_file,
    }

    target_function = functions_map.get(function_name)

    # Handle unknown function names gracefully
    if target_function is None:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    try:
        # Call the function dynamically using the arguments provided by the AI
        result = target_function(**function_args)
    except Exception as e:
        # Catch errors to prevent the agent from crashing
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": str(e)},
                )
            ],
        )

    # Return the successful function result wrapped in a proper response object
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result},
            )
        ],
    )

