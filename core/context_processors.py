# core/context_processors.py
from services.models import Service  # Service model ka path correct karo

def services_dropdown(request):
    services = Service.objects.all()
    return {'services': services}
