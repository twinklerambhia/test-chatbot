# import logging
# logger = logging.getLogger(__name__)
import os
import json
import traceback
from dotenv import load_dotenv
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from openai import OpenAI

from djangoapp.chatbot.presidio_utils import mask_pii, unmask_pii
from djangoapp.chatbot.functions import eligibility_check, get_tool_schema


load_dotenv()

# Setup OpenAI client for OpenRouter
client = OpenAI(
    base_url=os.getenv("OPENROUTER_API_BASE"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

conversation_memory = {}

@csrf_exempt
def chatbot_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST requests allowed"}, status=405)

    try:
        print("✅ chatbot_view reached",flush=True)
        data = json.loads(request.body)
        user_input = data.get("message", "")
        session_id = data.get("session_id", "default")

        if session_id not in conversation_memory:
            conversation_memory[session_id] = []

        # Step 1: Mask PII
        masked_input, original_entities = mask_pii(user_input)
        print(f"🔍 Masked input: {masked_input}",flush=True)

        # Step 2: Build messages
        messages = [{
        "role": "system",
        "content": (
            "You are a privacy-aware chatbot that collects a user's name, age, and email. "
            "User messages contain masked placeholders like <EMAIL_ADDRESS>. "
            "You must call the `eligibility_check` tool using the age and email (even if masked). "
            "Eligibility requires age > 18 AND a Gmail email address. "
            "If the tool confirms eligibility, do not recheck or question it. "
            "Trust the tool completely. "
            "Never ask the user to unmask their email. Respond clearly and confidently based on tool result."
        )}] + conversation_memory[session_id] + [{"role": "user", "content": masked_input}]

        # Step 3: Make chat completion request to OpenRouter
        completion = client.chat.completions.create(
            model="openai/gpt-4-1106-preview",
            messages=messages,
            tools=[get_tool_schema()],
            tool_choice="auto",
            extra_headers={
                "HTTP-Referer": "http://localhost:8000",  # or your site
                "X-Title": "DjangoBot"
            },
            max_tokens=150
        )

        reply = completion.choices[0].message

        # Step 4: Tool call handling
        if hasattr(reply, "tool_calls") and reply.tool_calls:
            tool_call = reply.tool_calls[0]

            args = json.loads(tool_call.function.arguments)
            result = eligibility_check(age=args["age"], email=args["email"])

            # Append tool use to messages
            messages.append({"role": "assistant", "tool_calls": [tool_call.model_dump()]})
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": "eligibility_check",
                "content": result
            })

            # Final assistant response with result
            final_completion = client.chat.completions.create(
                model="openai/gpt-4-1106-preview",
                messages=messages,
                max_tokens=150
            )
            final_reply = final_completion.choices[0].message.content
            print("📡 LLM system prompt and user message:", json.dumps(messages, indent=2))
        else:
            final_reply = reply.content

        # Step 5: Save masked conversation
        conversation_memory[session_id].append({"role": "user", "content": masked_input})
        conversation_memory[session_id].append({"role": "assistant", "content": final_reply})

        # Step 6: Unmask response
        unmasked = unmask_pii(final_reply, original_entities)
        print(f"\n🗂️ Conversation history for session '{session_id}':")
        for message in conversation_memory[session_id]:
            print(f"{message['role'].upper()}: {message['content']}")

        return JsonResponse({"response": unmasked})

    except Exception as e:
        return JsonResponse({
            "error": str(e),
            "trace": traceback.format_exc()
        })
