import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_MAP,run_tool
from Utilities.utilities import log
from types import SimpleNamespace

load_dotenv()

#Convert our collected tool calls into dict format for LLM API call
def build_tool_calls(tool_calls):
    payload=[]
    for tc in tool_calls:
        tool_call_dict={
            "id":tc.id,
            "type":"function",
            "function":{
                "name":tc.function.name,
                "arguments":tc.function.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

def stream_chat(history):

    stream=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )
    full_response=""
    calls={}
    label_printed=False

    try:

        for chunk in stream:
            if not chunk.choices:
                continue
            delta=chunk.choices[0].delta

            #1. Content Streaming: If we have content from LLM
            if delta.content:
                if not label_printed:
                    print("\n🤖 Assistant: ",end="", flush=True)
                    label_printed=True

                print(delta.content , end="",flush=True)
                full_response+=delta.content

            # 2. Tool Calls
            for tc in (delta.tool_calls or []):
                obj=calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None,function=SimpleNamespace(name="",arguments="")),
                    )
                if tc.id:
                    obj.id=tc.id
                if tc.function and tc.function.name:
                    obj.function.name+=tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\n  {Forced Stopped}")
    if label_printed:
        print()
    calls_list=[]
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response,calls_list

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages=[]

# system prompt
messages.append(
    {
        "role": "system",
        "content": (
            "You are a helpful assistant Give concise and accurate answers within 10 words."
            "You are an assistant with access to tools."
            "You are an assistant with access to tools."
            "Whenever the user asks for the current date or time, "
            "you MUST call get_current_time."
            "Whenever the user asks about current weather, "
            "you MUST call get_city_weather."
            "Never guess or generate current date, time, or weather "
            "from your training data."
        )
    }
)
max_steps=10

while True:
    user_input=input("\n👦 Suraj: ")
    
    if user_input.lower() in ["exit", "quit"]:
        break

    # user msg attached to prev chat
    messages.append({
        "role": "user", 
        "content": user_input
        })


    for step in range(max_steps):
        # 1st LLM CALL
        full_response,tool_calls=stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {step+1}: model requested {len(tool_calls)} tool calls")

        # assistant's tool-call response
        messages.append({
            "role":"assistant",
            "content": full_response,
            "tool_calls":build_tool_calls(tool_calls)
        })

        for tool_call in tool_calls:
            result =run_tool(tool_call)
            # tool with the result appended
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })
    else:
        fallback="Sorry limit exhausted . Cannot provide a response."
        messages.append({
            "role":"assistant",
            "content":fallback
        })
        print(f"\n🤖 Assistant: {fallback}\n")
        continue
