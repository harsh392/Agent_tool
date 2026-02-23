import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function
import sys 
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")


messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]



client = genai.Client(api_key=api_key)


for _ in range(20):
    # call the model, handle responses, etc.
    response = client.models.generate_content(
    model='gemini-2.5-flash', contents=messages,
    config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
    )
    for res_cand in response.candidates:
        messages.append(res_cand.content)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    
    if response.function_calls:
        function_responses = []

        for call in response.function_calls:
            # We extract the name and the arguments dictionary
            function_call_result = call_function(call, args.verbose)
            if function_call_result.parts is None:
                raise Exception("empty parts")
            if function_call_result.parts[0].function_response is None:
                raise Exception("empty .parts[0].function_response  ")
            
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("empty function_call_result.parts[0].function_response.response ")
            
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            function_responses.append(function_call_result.parts[0])
        
        messages.append(types.Content(role="user", parts=function_responses))
    else:
        print(response.text)
        break

else:
    print("Maximum iterations (20) reached without a final response")
    sys.exit(1)