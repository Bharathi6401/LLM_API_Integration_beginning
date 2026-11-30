
import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


# 1. Python function
def calculate_discount(price, discount_percentage):
    discount = price * (discount_percentage / 100)
    final_price = price - discount
    return final_price

available_functions = {
    "calculate_discount": calculate_discount
}
function_name = "delete_database"

if function_name not in available_functions:
    print("Rejected: Function is not allowed.")
function_name = "calculate_discount"

if function_name in available_functions:
    print("Function is allowed")
else:
    print("Function is not allowed")
# 2. Tool definition
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": "Calculate the final price after applying a discount percentage",
            "parameters": {
                "type": "object",
                "properties": {
                    "price": {
                        "type": "number",
                        "description": "Original price of the product"
                    },
                    "discount_percentage": {
                        "type": "number",
                        "description": "Discount percentage to apply"
                    }
                },
                "required": ["price", "discount_percentage"]
            }
        }
    }
]


# 3. First API request
user_prompt = (
    "Calculate a 10% discount on 1000 rupees and a 20% "
    "discount on 2000 rupees. Use the function separately for each calculation."
)

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {
            "role": "user",
            "content": user_prompt
        }
    ],
    tools=tools
)


# 4. Extract assistant message
message = response.choices[0].message

print("Number of tool calls:", len(message.tool_calls or []))


# 5. Execute every tool call
# 5. Safe tool execution

tool_results = []

for tool_call in message.tool_calls or []:

    function_name = tool_call.function.name

    if function_name not in available_functions:
        print("Rejected: Function is not allowed.")
        continue

    try:
        arguments = json.loads(tool_call.function.arguments)

        price = arguments.get("price")
        discount_percentage = arguments.get("discount_percentage")

        if type(price) not in (int, float) or type(discount_percentage) not in (int, float):
            raise ValueError("Price and discount must be numeric.")

        if price < 0:
            raise ValueError("Price cannot be negative.")

        if not 0 <= discount_percentage <= 100:
            raise ValueError("Discount must be between 0 and 100.")

        selected_function = available_functions[function_name]

        result = selected_function(**arguments)

        print("Calculation result:", result)

        tool_results.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        print("Tool execution failed:", error)


# 6. Build conversation history
messages = [
    {
        "role": "user",
        "content": user_prompt
    },
    message
]

messages.extend(tool_results)


# 7. Second API request
# 6. Prepare results for the final AI response

if tool_results:

    results_text = "\n".join(
        [
            f"Calculation {i + 1}: {item['content']}"
            for i, item in enumerate(tool_results)
        ]
    )

    # 7. Second API request
  # 7. Check whether all calculations were completed

if len(tool_results) == 2:

    results_text = "\n".join(
        [
            f"Calculation {i + 1}: {item['content']}"
            for i, item in enumerate(tool_results)
        ]
    )

    final_response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Use only the Python results provided. "
                    "Do not invent missing results."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Original request: {user_prompt}\n\n"
                    f"Python results:\n{results_text}\n\n"
                    "Explain the results clearly."
                )
            }
        ]
    )

    print("\nFinal AI Response:")
    print(final_response.choices[0].message.content)

else:
    print(
        f"Only {len(tool_results)} Python result(s) received. "
        "Cannot provide the complete answer."
    )