from django.contrib import admin
from django.urls import path, include
# from django.shortcuts import redirect _____ per ora lo tolgo 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('games.urls', namespace='games')), 
]