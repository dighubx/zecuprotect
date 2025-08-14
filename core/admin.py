from django.contrib import admin
from .models import ConsultationRequest
from .models import HRMLead
from .models import ContactMessage


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'company', 'contact_number', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'company', 'contact_number', 'message')
    ordering = ('-created_at',)
    readonly_fields = ('name', 'email', 'company', 'contact_number', 'message', 'created_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'email', 'contact_number', 'company', 'message')
        }),
        ('Meta Info', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )


@admin.register(HRMLead)
class HRMLeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'company', 'created_at')
    search_fields = ('name', 'email', 'phone', 'company')



@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile', 'subject', 'created_at')
    search_fields = ('name', 'email', 'mobile', 'subject', 'message')
    ordering = ('-created_at',)
    readonly_fields = ('name', 'email', 'mobile', 'subject', 'message', 'created_at')

    fieldsets = (
        (None, {
            'fields': ('name', 'email', 'mobile', 'subject', 'message')
        }),
        ('Meta Info', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )