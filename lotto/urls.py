# lotto/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'), 
    
    path('admin_draw/', views.admin_draw, name='admin_draw'),
    
    path('admin_results/', views.admin_results, name='admin_results'),
]
