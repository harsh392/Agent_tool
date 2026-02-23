import subprocess
import os
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
        try:
            working_dir_abs = os.path.abspath(working_directory)
            target_file_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

            valid_target_dir = os.path.commonpath([working_dir_abs, target_file_dir]) == working_dir_abs
            
            if not valid_target_dir:
                return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

            is_file = os.path.isfile(target_file_dir)
            if is_file == False:
                return f'Error: "{file_path}" does not exist or is not a regular file'

            if file_path[-3:] != '.py':
                return f'Error: "{file_path}" is not a Python file'

            absolute_file_path = target_file_dir
            command = ["python", absolute_file_path]
            if args:
                command.extend(args)

            result = subprocess.run(
                command,
                capture_output = True,
                text = True,
                timeout = 30,
            )

            output_str = ''
            if result.returncode != 0:
                output_str += f"Process exited with code {result.returncode}"
            
            if result.stdout == '' and result.stderr == '':
                output_str += "No output produced"
            elif result.stdout != '':
                output_str += f"STDOUT: {result.stdout}"
            elif result.stderr != '':
                output_str += f"STDERR: {result.stderr}"
            else:
                output_str += f"STDOUT: {result.stdout}" + f"STDERR: {result.stderr}"
            
            return output_str

        except Exception as e:
            return f"Error: executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="runs the py file mentioned in the file_path variable relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path of the file you want to run , relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="arguments to pass when running the py file mentioned in the file_path variable",
            ),

        },
    ),
)

