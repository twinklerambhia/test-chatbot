# chatbot/functions.py

# def eligibility_check(age, email):
#     if not isinstance(email, str) or not email.endswith("@gmail.com"):
#         return "Only Gmail addresses are eligible."
    
#     if age < 18:
#         return "You must be at least 18 years old to be eligible."
    
#     return "You are eligible based on your age and Gmail address."

def eligibility_check(age, email):
    if age < 18:
        return "❌ Not eligible: Age must be above 18."
    # If it's a masked email placeholder, assume it's Gmail
    if email == "<EMAIL_ADDRESS>":
        return "✅ You are eligible based on your age and Gmail address."
    
    # If unmasked, validate domain
    if not email.lower().endswith("@gmail.com"):
        return "❌ Not eligible: Only Gmail addresses are allowed."
    return "✅ You are eligible based on your age and Gmail address."


# Tool format for OpenRouter (OpenAI-style)
def get_tool_schema():
    return {
        "type": "function",
        "function": {
            "name": "eligibility_check",
            "description": "Checks if a user is eligible based on age > 18 and a Gmail address.",
            "parameters": {
                "type": "object",
                "properties": {
                    "age": {"type": "integer", "description": "Age of the user"},
                    "email": {"type": "string", "description": "Email address"},
                },
                "required": ["age", "email"]
            }
        }
    }
