from django.contrib import admin
from .models import Service, ServiceFeature, ServiceStep, ServiceFAQ,ServiceContact

class FeatureInline(admin.TabularInline):
    model = ServiceFeature
    extra = 1

class StepInline(admin.TabularInline):
    model = ServiceStep
    extra = 1

class FAQInline(admin.TabularInline):
    model = ServiceFAQ
    extra = 1

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'show_on_homepage')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [FeatureInline, StepInline, FAQInline]


@admin.register(ServiceContact)
class ServiceContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'service', 'submitted_at']
    list_filter = ['submitted_at']
    search_fields = ['name', 'email', 'message']