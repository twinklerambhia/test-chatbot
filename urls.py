from django.contrib import admin
from django.urls import path,include
from djangoapp.chatbot.views import chatbot_view  # ✅ import from app.chatbot.views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('chatbot/', chatbot_view, name='chatbot'),  # ✅ now accessible at /chatbot/
    path('', include('djangoapp.urls')), 
    path('', include('djangoapp.chatbot.urls')), # ✅ This line includes your app's urls
]
