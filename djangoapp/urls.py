"""
URL configuration for djangoapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django.urls import path
from . import views  # this imports views.py
from djangoapp.chatbot.views import chatbot_view  # ✅ import from app.chatbot.views

urlpatterns = [
    path('chatbot/', chatbot_view, name='chatbot'),  # ✅ now accessible at /chatbot/
    path('admin/', admin.site.urls),
    path("test-api-key/", views.test_api_key, name="test_api_key"),
    # path('', include('djangoapp.chatbot.urls')), 
]


