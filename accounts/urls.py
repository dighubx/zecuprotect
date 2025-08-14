# accounts/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('enter-email/', views.enter_email_view, name='enter_email'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('set-password/', views.set_password_view, name='set_password'),
    path('select-role/', views.select_role_view, name='select_role'),
    path('complete-profile/', views.complete_profile_view, name='complete_profile'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),

]
