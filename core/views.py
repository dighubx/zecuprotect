from django.shortcuts import render,redirect
from services.models import Service
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.contrib import messages
from .models import ConsultationRequest
from django.core.mail import EmailMultiAlternatives
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import HRMLead
from django.conf import settings
from .models import ContactMessage

import os


def landing_page(request):
    services = Service.objects.filter(show_on_homepage=True)[:6]
    return render(request, 'core/landing.html', {
        'services': services
    })




def consultation_request(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        contact_number = request.POST.get('phone')  # matches the input name
        company = request.POST.get('company', '')
        message = request.POST.get('message', '')

        # Save to database
        ConsultationRequest.objects.create(
            name=name,
            email=email,
            contact_number=contact_number,
            company=company,
            message=message
        )

        # Send internal notification email to your team
        send_mail(
            subject="New Consultation Request",
            message=f"Name: {name}\nEmail: {email}\nPhone: {contact_number}\nCompany: {company}\n\nMessage:\n{message}",
            from_email='Zecurix <hello@zecurix.com>',
            recipient_list=['yourteam@zecurix.com'],
            fail_silently=False,
        )

        # Send confirmation to user
        send_mail(
            subject="Thank you for contacting Zecurix",
            message=f"Hi {name},\n\nThank you for reaching out to Zecurix. We’ve received your consultation request and will get back to you shortly.\n\nBest regards,\nZecurix Team",
            from_email='Zecurix <hello@zecurix.com>',
            recipient_list=[email],
            fail_silently=False,
        )

        messages.success(request, "Thank you! We’ve received your request.")
        return redirect(request.META.get('HTTP_REFERER', '/'))

    return redirect('/')



@csrf_exempt
def hrm_lead_submit(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        company = request.POST.get('company', '')
        message = request.POST.get('message', '')

        # Save to DB
        lead = HRMLead.objects.create(
            name=name,
            email=email,
            phone=phone,
            company=company,
            message=message
        )

        # --- Send confirmation email to user with brochure PDF ---
        user_subject = "Thanks for Exploring Zecurix HRM+ Suite"
        user_body = f"""
Dear {name},

Thank you for your interest in Zecurix's HRM+ Suite. Our team will contact you shortly.

In the meantime, please find our brochure attached.

Best regards,  
Zecurix Team
        """

        user_email = EmailMultiAlternatives(
            subject=user_subject,
            body=user_body,
            from_email='Zecurix <hello@zecurix.com>',  # ✅ FIXED
            to=[email]
        )

        # 📎 Attach the brochure
        brochure_path = os.path.join(settings.BASE_DIR, 'media', 'brochures', 'zecurix-hrm-suite.pdf')
        if os.path.exists(brochure_path):
          with open(brochure_path, 'rb') as pdf:
            user_email.attach('Zecurix_HRM_Brochure.pdf', pdf.read(), 'application/pdf')

        user_email.send()

        # --- Internal team email ---
        team_subject = "New HRM+ Lead Captured"
        team_body = f"""
A new lead has expressed interest in HRM+:

Name: {name}
Email: {email}
Phone: {phone}
Company: {company}
Message: {message}
        """

        team_email = EmailMultiAlternatives(
            subject=team_subject,
            body=team_body,
            from_email='Zecurix <hello@zecurix.com>',  # ✅ FIXED
            to=['sales@zecurix.com']
        )
        team_email.send()

        return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=400)




def about(request):
    return render(request, 'landing pages/about.html') 








@csrf_exempt
def contact_modal_submit(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        # Save to DB
        ContactMessage.objects.create(
            name=name,
            mobile=mobile,
            email=email,
            subject=subject,
            message=message,
        )

        # Send confirmation email to user
        user_subject = "Thank you for contacting Zecurix"
        user_body = f"""Hi {name},

Thank you for reaching out to Zecurix. We have received your message and will get back to you soon.

Best regards,
Zecurix Team
"""
        send_mail(
            subject=user_subject,
            message=user_body,
            from_email='Zecurix <hello@zecurix.com>',
            recipient_list=[email],
            fail_silently=False,
        )

        # Send notification email to internal team
        team_subject = f"New Contact Message from {name}"
        team_body = f"""
New message received:

Name: {name}
Mobile: {mobile}
Email: {email}
Subject: {subject}
Message:
{message}
        """
        send_mail(
            subject=team_subject,
            message=team_body,
            from_email='Zecurix <hello@zecurix.com>',
            recipient_list=['yourteam@zecurix.com'],  # Update this
            fail_silently=False,
        )

        return JsonResponse({'status': 'success', 'message': 'Thanks for contacting Zecurix!'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request.'})


