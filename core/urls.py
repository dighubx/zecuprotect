from django.urls import path
from . import views

urlpatterns = [
    path('consultation-request/', views.consultation_request, name='consultation_request'),
    path('submit-hrm-lead/', views.hrm_lead_submit, name='hrm_lead_submit'),
    path('about/', views.about, name='about'),
    path('contact-modal-submit/', views.contact_modal_submit, name='contact_modal_submit'),



]
