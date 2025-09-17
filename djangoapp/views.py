from django.http import JsonResponse
import os

def test_api_key(request):
    return JsonResponse({"api_key": os.getenv("OPENAI_API_KEY")})
