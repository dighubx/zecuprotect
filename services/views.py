from django.shortcuts import render, get_object_or_404,redirect
from .models import Service
from .models import ServiceContact  # Import at top
from django.contrib import messages
from django.core.mail import send_mail


def services_list(request):
    services = Service.objects.all()
    return render(request, 'services/services_list.html', {'services': services})


def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug)
    return render(request, 'services/service_detail.html', {'service': service})




def service_contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        service_title = request.POST.get('service_title')

        # Get the service object
        try:
            service = Service.objects.get(title=service_title)
        except Service.DoesNotExist:
            service = None

        if service:
            # Save to database
            ServiceContact.objects.create(
                service=service,
                name=name,
                email=email,
                message=message
            )

        # ✅ Send email notification with clean "from" address
        send_mail(
            subject=f"Inquiry about {service_title}",
            message=f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}",
            from_email='hello@zecurix.com',  # ✅ must match Zoho config
            recipient_list=['yourteam@zecurix.com'],
            fail_silently=False,
        )

        messages.success(request, "Thank you! We'll get back to you soon.")
        return redirect(request.META.get('HTTP_REFERER', '/'))

    return redirect('/')
