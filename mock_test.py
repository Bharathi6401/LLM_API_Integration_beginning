
from unittest.mock import Mock


# 1. Custom exception for testing
class FakeRateLimitError(Exception):
    pass


# 2. Create fake API client
mock_client = Mock()


# 3. Create fake response
fake_message = Mock()
fake_message.content = "This is a fake AI response!"

fake_choice = Mock()
fake_choice.message = fake_message

fake_response = Mock()
fake_response.choices = [fake_choice]


# 4. Configure API behavior:
# First call: error
# Second call: error
# Third call: success

mock_client.chat.completions.create.side_effect = [
    FakeRateLimitError("Rate limit exceeded"),
    FakeRateLimitError("Rate limit exceeded"),
    fake_response
]


# 5. Retry logic
max_retries = 3

for attempt in range(max_retries):

    try:
        response = mock_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": "What is Python?"}
            ]
        )

        print("Success:", response.choices[0].message.content)
        break

    except FakeRateLimitError as error:
        wait_time = 2 ** attempt
        print(f"{error}. Retrying in {wait_time} seconds...")

else:
    print("Maximum retries reached.")


# 6. Verify API calls
print(
    "Number of API calls:",
    mock_client.chat.completions.create.call_count
)


# from unittest.mock import Mock
# from unittest.mock import Mock, patch
# from openai import RateLimitError
# # Create a fake API client
# mock_client = Mock()

# # Create a fake response structure
# fake_message = Mock()
# fake_message.content = "This is a fake AI response!"

# fake_choice = Mock()
# fake_choice.message = fake_message

# fake_response = Mock()
# fake_response.choices = [fake_choice]

# # Configure the fake API response
# mock_client.chat.completions.create.return_value = fake_response

# # Make the fake API request
# response = mock_client.chat.completions.create(
#     model="openai/gpt-oss-20b",
#     messages=[
#         {"role": "user", "content": "What is Python?"}
#     ]
# )

# print(response.choices[0].message.content)

# # Verify the API method was called
# mock_client.chat.completions.create.assert_called_once()

# print("API call verification successful!")
