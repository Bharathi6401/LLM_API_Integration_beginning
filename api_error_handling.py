
import os
from dotenv import load_dotenv

from openai import (
    OpenAI,
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    APIStatusError
)
import time

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


max_retries = 3

for attempt in range(max_retries):
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": "What is Python?"}
            ],
            timeout=20
        )

        print(response.choices[0].message.content)
        break

    except RateLimitError:
        wait_time = 2 ** attempt

        print(
            f"Rate limit exceeded. "
            f"Retrying in {wait_time} seconds..."
        )

        time.sleep(wait_time)

    except Exception as error:
        print("API request failed:", error)
        break

else:
    print("Maximum retries reached. Please try again later.")
