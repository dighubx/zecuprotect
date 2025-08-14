# services/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.services_list, name='services'),  # All services
    path('<slug:slug>/', views.service_detail, name='service_detail'),  # Detail page
    path('service/contact/', views.service_contact, name='service_contact'),

]
