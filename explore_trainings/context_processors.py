from .models import Enrollment

def user_has_enrollment(request):
    if request.user.is_authenticated:
        has_enrollment = Enrollment.objects.filter(user=request.user).exists()
        return {'has_enrollment': has_enrollment}
    return {'has_enrollment': False}
