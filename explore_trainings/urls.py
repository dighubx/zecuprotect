# from django.urls import path
# from . import views

# urlpatterns = [
#     path('trainings/', views.training_list, name='explore_trainings'),
#     path('<slug:slug>/', views.training_detail, name='training_detail'),
#     path('<slug:slug>/enroll/', views.enroll_in_training, name='enroll_in_training'),
#     path('<slug:slug>/start/', views.start_training, name='start_training'),

#     # 🚨 Add these two routes below:
#     path('<slug:slug>/test/', views.take_test, name='take_test'),  # only for POST
#     path('<slug:slug>/test/result/', views.test_result, name='test_result'),  # for GET after redirect
#     path('<slug:slug>/certificate/', views.certificate_page, name='certificate_page'),
#     path('<slug:slug>/complete-certificate-info/', views.complete_certificate_info, name='complete_certificate_info'),


# ]

# from django.urls import path
# from . import views

# from .views import complete_certificate_info

# urlpatterns = [
#     path('trainings/', views.training_list, name='explore_trainings'),

#     # Training detail and enrollment
#     path('<slug:slug>/', views.training_detail, name='training_detail'),
#     path('<slug:slug>/enroll/', views.enroll_in_training, name='enroll_in_training'),
#     path('<slug:slug>/start/', views.start_training, name='start_training'),

#     # Test system
#     path('<slug:slug>/test/', views.take_test, name='take_test'),
#     path('<slug:slug>/test/result/', views.test_result, name='test_result'),

#     # Certificate Info form (✅ this was missing earlier)
#     path('<slug:slug>/complete-certificate-info/', views.complete_certificate_info, name='complete_certificate_info'),

#     # Certificate page after passing test
#     path('<slug:slug>/certificate/', views.certificate_page, name='certificate_page'),
#     path('<slug:slug>/certificate/download/', views.generate_certificate_pdf, name='download_certificate'),
#       path(
#         'dashboard/individual/trainings/<slug:slug>/complete-certificate-info/',
#         complete_certificate_info,
#         name='complete_certificate_info'
#     ),

    
# ]



# from django.urls import path
# from . import views

# urlpatterns = [
#     path('trainings/', views.training_list, name='explore_trainings'),

#     # Training detail and enrollment
#     path('<slug:slug>/', views.training_detail, name='training_detail'),
#     path('<slug:slug>/enroll/', views.enroll_in_training, name='enroll_in_training'),
#     path('<slug:slug>/start/', views.start_training, name='start_training'),

#     # Test system
#     path('<slug:slug>/test/', views.take_test, name='take_test'),
#     path('<slug:slug>/test/result/', views.test_result, name='test_result'),

#     # Certificate info form
#     path('<slug:slug>/complete-certificate-info/', views.complete_certificate_info, name='complete_certificate_info'),

#     # Certificate result and download
#     path('<slug:slug>/certificate/', views.certificate_page, name='certificate_page'),
#     path('<slug:slug>/certificate/download/', views.generate_certificate_pdf, name='download_certificate'),
#     path('trainings/', views.training_list, name='my_trainings'),
#     path('trainings/', views.training_list, name='training_list'),
#     path('my-certificates/', views.my_certificates, name='my_certificates'),

# ]

from django.urls import path
from . import views

urlpatterns = [
    # My trainings & certificates
    path('trainings/', views.training_list, name='explore_trainings'),
    path('my-trainings/', views.training_list, name='my_trainings'),
    path('my-certificates/', views.my_certificates, name='my_certificates'),

    # Training detail and enrollment
    path('<slug:slug>/enroll/', views.enroll_in_training, name='enroll_in_training'),
    path('<slug:slug>/start/', views.start_training, name='start_training'),

    # Test system
    path('<slug:slug>/test/', views.take_test, name='take_test'),
    path('<slug:slug>/test/result/', views.test_result, name='test_result'),

    # Certificate info form
    path('<slug:slug>/complete-certificate-info/', views.complete_certificate_info, name='complete_certificate_info'),

    # Certificate result and download
    path('<slug:slug>/certificate/', views.certificate_page, name='certificate_page'),
    path('<slug:slug>/certificate/download/', views.generate_certificate_pdf, name='download_certificate'),

    # Training detail last me rakhna
    path('<slug:slug>/', views.training_detail, name='training_detail'),
]
