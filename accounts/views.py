# accounts/views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from .models import OTPVerification, UserProfile
from django.utils import timezone
import random
from django.core.mail import send_mail
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import os
from explore_trainings.models import Enrollment,TestQuestion,TestAttempt,CertificateInfo
from services.models import Service


def send_otp_to_email(email):
    otp = str(random.randint(100000, 999999))
    OTPVerification.objects.create(email=email, otp=otp)

    subject = 'Your One-Time Password (OTP) - Zecurix'
    message = f'Hi,\n\nYour OTP is: {otp}\nIt will expire in 5 minutes.\n\nThanks,\nTeam Zecurix'
    from_email = 'Zecurix <hello@zecurix.com>'

    send_mail(subject, message, from_email, [email])

    print(f"[DEBUG] Sent OTP {otp} to {email}")

def enter_email_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        # 🔐 Check if user already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered. Please login instead.")
            return redirect('enter_email')

        send_otp_to_email(email)
        messages.success(request, f"OTP sent to {email}")
        return redirect('verify_otp')

    return render(request, 'accounts/enter_email.html')

def verify_otp_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        otp = request.POST['otp']

        try:
            record = OTPVerification.objects.filter(email=email, otp=otp).latest('created_at')
        except OTPVerification.DoesNotExist:
            messages.error(request, "Invalid OTP.")
            return redirect('verify_otp')

        if not record.is_valid():
            messages.error(request, "OTP expired or already used.")
            return redirect('verify_otp')

        record.is_used = True
        record.save()
        request.session['user_email'] = email
        return redirect('set_password')

    return render(request, 'accounts/verify_otp.html')

def set_password_view(request):
    email = request.session.get('user_email')
    if not email:
        return redirect('enter_email')

    if request.method == 'POST':
        password = request.POST['password']
        if User.objects.filter(username=email).exists():
            messages.error(request, "Account already exists.")
            return redirect('set_password')

        user = User.objects.create(
            username=email,
            email=email,
            password=make_password(password)
        )
        request.session['user_id'] = user.id
        return redirect('select_role')

    return render(request, 'accounts/set_password.html')

def select_role_view(request):
    if request.method == 'POST':
        role = request.POST['role']
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('enter_email')
        
        user = User.objects.get(id=user_id)
        UserProfile.objects.create(user=user, role=role)
        return redirect('complete_profile')

    return render(request, 'accounts/select_role.html')

def complete_profile_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('enter_email')
    
    user = User.objects.get(id=user_id)
    profile = user.userprofile

    if request.method == 'POST':
        if profile.role == 'company':
            profile.company_name = request.POST.get('company_name')
        else:
            profile.phone_number = request.POST.get('phone_number')
        profile.save()
        messages.success(request, "Profile completed successfully!")
        return redirect('/')  # Later: redirect to dashboard

    template = 'accounts/complete_profile_company.html' if profile.role == 'company' else 'accounts/complete_profile_individual.html'
    return render(request, template)




def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)

            if user is not None:
                login(request, user)
                role = user.userprofile.role
                if role == 'company':
                    return redirect('/dashboard/company/')
                else:
                    return redirect('/dashboard/individual/')
            else:
                messages.error(request, "Invalid email or password")
        except User.DoesNotExist:
            messages.error(request, "No account found with this email")

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def company_dashboard(request):
    return render(request, 'dashboard/company.html')

@login_required
def individual_dashboard(request):
    services = Service.objects.filter(show_on_homepage=True)[:6]
    return render(request, 'dashboard/individual.html', {
        'services': services
    })
# accounts/views.py

@login_required
def user_dashboard(request):
    user = request.user

    # Enrolled trainings
    enrolled_trainings = Enrollment.objects.filter(user=user).select_related('training')

    # Completed trainings (passed tests)
    completed_trainings = TestAttempt.objects.filter(user=user, passed=True).select_related('training_test__training')

    # Test attempts (all)
    test_attempts = TestAttempt.objects.filter(user=user).select_related('training_test__training')

    # Certificates = trainings where test is passed
    certificates = completed_trainings

    # Profile info
    certificate_info = CertificateInfo.objects.filter(user=user).first()

    # Optional: Announcements or notices (if you later add)
    notices = []  # Placeholder; integrate from model if you add one

    context = {
        'enrolled_trainings': enrolled_trainings,
        'completed_trainings': completed_trainings,
        'test_attempts': test_attempts,
        'certificates': certificates,
        'certificate_info': certificate_info,
        'notices': notices,
    }

    return render(request, 'dashboard/user_dashboard.html', context)