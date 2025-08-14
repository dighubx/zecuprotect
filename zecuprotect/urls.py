from django.contrib import admin
from django.urls import path,include
from core.views import landing_page
from accounts import views as accounts_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', landing_page, name='landing_page'),  # root URL
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),  # accounts app
    path('services/', include('services.urls')),
    


    # Dashboards
    path('dashboard/individual/', accounts_views.individual_dashboard, name='individual_dashboard'),
    path('dashboard/company/', accounts_views.company_dashboard, name='company_dashboard'),
    path('dashboard/individual/user-dashboard/', accounts_views.user_dashboard, name='user_dashboard'),

    # Training section inside dashboard
    path('dashboard/individual/trainings/', include('explore_trainings.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
