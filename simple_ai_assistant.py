import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_MAP,run_tool
from Utilities.utilities import log


load_dotenv()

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
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS,
            )
        
        msg=response.choices[0].message
  
        if not msg.tool_calls:
            break

        log(f"Step {step+1}: model requested {len(msg.tool_calls)} tool calls")

        # assistant's tool-call response
        print(msg.tool_calls)
        messages.append(msg)

        for tool_call in msg.tool_calls:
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


    messages.append({
        "role": "assistant",
        "content": msg.content  
    })
    print("\n🤖 Assistant: " + (msg.content or "Sorry, I don't have a response for that."))
