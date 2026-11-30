
def validate_response(content):

    if content is None:
        raise ValueError("API response is missing.")

    if not isinstance(content, str):
        raise TypeError("API response must be a string.")

    if not content.strip():
        raise ValueError("API response is empty.")

    return content


# Test the function
response_content = 12345
try:
    result = validate_response(response_content)
    print("Valid response:", result)

except (ValueError, TypeError) as error:
    print("Validation failed:", error)
