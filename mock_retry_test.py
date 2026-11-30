
from unittest.mock import Mock

# Create a fake API client
mock_client = Mock()

# Fake successful response
fake_response = Mock()
fake_response.choices = [
    Mock(message=Mock(content="Mock API succeeded!"))
]

# Create a custom exception for testing
class FakeRateLimitError(Exception):
    pass

# Simulate first failure, then success
mock_client.chat.completions.create.side_effect = [
    FakeRateLimitError("Rate limit exceeded"),
    fake_response
]

# Retry logic
max_retries = 3

for attempt in range(max_retries):
    try:
        response = mock_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": "What is Python?"}
            ]
        )

        print(response.choices[0].message.content)
        break

    except FakeRateLimitError as error:
        print(f"Attempt {attempt + 1} failed: {error}")

else:
    print("Maximum retries reached.")

# Verify number of API calls
print("Total API calls:", mock_client.chat.completions.create.call_count)
