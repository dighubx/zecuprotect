from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.views.decorators.http import require_POST
from .models import Training, Enrollment, TrainingTest, TestQuestion, TestAttempt, TrainingContent, CertificateInfo
from django.contrib import messages
from django.template.loader import render_to_string
from django.http import HttpResponse
from weasyprint import HTML
import tempfile


@login_required
def training_list(request):
    if hasattr(request.user, 'userprofile') and request.user.userprofile.role == 'individual':
        trainings = Training.objects.filter(is_active=True).order_by('-created_at')
        return render(request, 'explore_trainings/training_list.html', {'trainings': trainings})
    return redirect('landing_page')


@login_required
def training_detail(request, slug):
    if hasattr(request.user, 'userprofile') and request.user.userprofile.role == 'individual':
        training = get_object_or_404(Training, slug=slug, is_active=True)
        is_enrolled = Enrollment.objects.filter(user=request.user, training=training).exists()
        modules = training.contents.all() if is_enrolled else []

        return render(request, 'explore_trainings/training_detail.html', {
            'training': training,
            'is_enrolled': is_enrolled,
            'modules': modules
        })
    return redirect('landing_page')


@login_required
def enroll_in_training(request, slug):
    training = get_object_or_404(Training, slug=slug)

    if Enrollment.objects.filter(user=request.user, training=training).exists():
        messages.info(request, "You are already enrolled in this training.")
    else:
        Enrollment.objects.create(user=request.user, training=training)
        messages.success(request, "Successfully enrolled in training.")

    return redirect('user_dashboard')


@login_required
def start_training(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)

    if not Enrollment.objects.filter(user=request.user, training=training).exists():
        messages.error(request, "You need to enroll before starting this training.")
        return redirect('training_detail', slug=slug)

    modules = training.contents.all().order_by('order')
    selected_module_id = request.GET.get('module')
    selected_module = modules.filter(id=selected_module_id).first() if selected_module_id else modules.first()

    # Get the list of modules as Python list
    module_list = list(modules)
    try:
        current_index = module_list.index(selected_module)
    except ValueError:
        current_index = 0

    prev_module = module_list[current_index - 1] if current_index > 0 else None
    next_module = module_list[current_index + 1] if current_index < len(module_list) - 1 else None

    # Existing test-related logic
    test_status = None
    attempt_count = 0
    can_take_test = False
    try:
        training_test = training.test
        attempt_count = TestAttempt.objects.filter(user=request.user, training_test=training_test).count()
        passed = TestAttempt.objects.filter(user=request.user, training_test=training_test, passed=True).exists()

        if passed:
            test_status = 'passed'
        elif attempt_count >= 5:
            test_status = 'max_attempts'
        else:
            can_take_test = True
    except TrainingTest.DoesNotExist:
        training_test = None

    return render(request, 'explore_trainings/start_training.html', {
        'training': training,
        'modules': modules,
        'selected_module': selected_module,
        'prev_module': prev_module,
        'next_module': next_module,
        'test_status': test_status,
        'can_take_test': can_take_test,
        'attempt_count': attempt_count,
    })

@login_required
def take_test(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)

    try:
        training_test = training.test
    except TrainingTest.DoesNotExist:
        messages.error(request, "No test found for this training.")
        return redirect('start_training', slug=slug)

    if request.method == 'POST':
        # Check attempt count
        attempt_count = TestAttempt.objects.filter(user=request.user, training_test=training_test).count()
        if attempt_count >= 5:
            messages.error(request, "Maximum test attempts reached.")
            return redirect('test_result', slug=slug)

        if TestAttempt.objects.filter(user=request.user, training_test=training_test, passed=True).exists():
            messages.info(request, "You already passed this test.")
            return redirect('test_result', slug=slug)

        # Evaluate answers
        total_questions = training_test.questions.count()
        correct_answers = 0

        for question in training_test.questions.all():
            user_answer = request.POST.get(f"question_{question.id}")
            if user_answer and user_answer.upper() == question.correct_option:
                correct_answers += 1

        score_percentage = round((correct_answers / total_questions) * 100)
        passed = score_percentage >= training_test.passing_score

        TestAttempt.objects.create(
            user=request.user,
            training_test=training_test,
            score=score_percentage,
            passed=passed
        )

        return redirect('test_result', slug=slug)

    # GET request — show MCQ form without any redirects
    questions = training_test.questions.all()
    return render(request, 'explore_trainings/take_test.html', {
        'training': training,
        'test': training_test,
        'questions': questions
    })


@login_required
def test_result(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)
    if not hasattr(training, 'test'):
        messages.error(request, "This training does not have a test.")
        return redirect('start_training', slug=slug)

    test = training.test
    user = request.user
    attempts = TestAttempt.objects.filter(user=user, training_test=test).order_by('-submitted_at')

    if not attempts.exists():
        messages.error(request, "You have not taken the test yet.")
        return redirect('start_training', slug=slug)

    latest_attempt = attempts.first()
    attempt_count = attempts.count()
    max_attempts = 5
    can_retry = not latest_attempt.passed and attempt_count < max_attempts

    # 👇 Yahi pe check kar lo
    cert_info = CertificateInfo.objects.filter(user=user).first()
    cert_info_exists = cert_info is not None
    has_filled_certificate_info = cert_info_exists  # same thing

    return render(request, 'explore_trainings/test_result.html', {
        'training': training,
        'test': test,
        'latest_attempt': latest_attempt,
        'attempt_count': attempt_count,
        'max_attempts': max_attempts,
        'can_retry': can_retry,
        'cert_info_exists': cert_info_exists,
        'has_filled_certificate_info': has_filled_certificate_info,  # 👈 ADD THIS
    })


@login_required
def continue_training(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)
    
    if not Enrollment.objects.filter(user=request.user, training=training).exists():
        messages.error(request, "Please enroll in the training first.")
        return redirect('training_detail', slug=slug)

    modules = TrainingContent.objects.filter(training=training).order_by('order')
    selected_module = modules.first()

    return redirect('start_training', slug=slug)

@login_required
def complete_certificate_info(request, slug):
    training = get_object_or_404(Training, slug=slug)

    # Ensure user is enrolled
    if not Enrollment.objects.filter(user=request.user, training=training).exists():
        messages.error(request, "You must enroll in this training before submitting certificate info.")
        return redirect('training_detail', slug=slug)

    # If info already filled, skip
    if CertificateInfo.objects.filter(user=request.user).exists():
        return redirect('test_result', slug=slug)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone_number = request.POST.get('phone_number')
        date_of_birth = request.POST.get('date_of_birth')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        country = request.POST.get('country')
        postal_code = request.POST.get('postal_code')
        organization = request.POST.get('organization')
        job_title = request.POST.get('job_title')

        # Check all fields are filled
        if not all([full_name, phone_number, date_of_birth, address, city, state, country, postal_code, organization, job_title]):
            messages.error(request, "Please fill all required fields.")
            return redirect('test_result', slug=slug)

        # Save to DB
        CertificateInfo.objects.create(
            user=request.user,
            full_name=full_name,
            phone_number=phone_number,
            date_of_birth=date_of_birth,
            address=address,
            city=city,
            state=state,
            country=country,
            postal_code=postal_code,
            organization=organization,
            job_title=job_title,
        )

        messages.success(request, "Your certificate information has been saved.")
        return redirect('test_result', slug=slug)

    # If GET hit accidentally
    return redirect('test_result', slug=slug)



@login_required
def certificate_page(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)
    test = training.test

    try:
        attempt = TestAttempt.objects.get(user=request.user, training_test=test, passed=True)
    except TestAttempt.DoesNotExist:
        messages.error(request, "You must pass the test to view your certificate.")
        return redirect('test_result', slug=slug)

    try:
        user_profile = CertificateInfo.objects.get(user=request.user)
    except CertificateInfo.DoesNotExist:
        return redirect('complete_certificate_info', slug=slug)

    certificate_id = f"zecurix-{training.id}-{attempt.id}-{user_profile.id}"
    completed_date = attempt.submitted_at

    return render(request, 'explore_trainings/certificate_page.html', {
        'training': training,
        'user_profile': user_profile,
        'completed_date': completed_date,
        'certificate_id': certificate_id,
    })


@login_required
def generate_certificate_pdf(request, slug):
    training = get_object_or_404(Training, slug=slug, is_active=True)

    # Ensure passed test
    try:
        test = training.test
    except TrainingTest.DoesNotExist:
        messages.error(request, "Training does not have a test.")
        return redirect('start_training', slug=slug)

    attempt = TestAttempt.objects.filter(
        user=request.user, training_test=test, passed=True
    ).order_by('-submitted_at').first()

    if not attempt:
        messages.error(request, "You must pass the test to download the certificate.")
        return redirect('test_result', slug=slug)

    html_string = render_to_string('explore_trainings/certificate_template.html', {
        'user': request.user,
        'training': training,
        'attempt': attempt,
        'request': request,
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'filename="certificate_{training.slug}.pdf"'

    with tempfile.NamedTemporaryFile(delete=True) as output:
        HTML(string=html_string).write_pdf(target=output.name)
        output.seek(0)
        response.write(output.read())

    return response

@login_required
def my_certificates(request):
    try:
        user_profile = CertificateInfo.objects.get(user=request.user)
    except CertificateInfo.DoesNotExist:
        user_profile = None

    passed_attempts = TestAttempt.objects.filter(
        user=request.user,
        passed=True
    ).select_related('training_test__training')

    completed_trainings = []

    if user_profile:
        for attempt in passed_attempts:
            training = attempt.training_test.training
            certificate_id = f"zecurix-{training.id}-{attempt.id}-{user_profile.id}"
            completed_date = attempt.submitted_at

            completed_trainings.append({
                'training': training,
                'completed_date': completed_date,
                'certificate_id': certificate_id,
            })

    context = {
        'completed_trainings': completed_trainings,
        'user_profile': user_profile,
    }
    return render(request, 'explore_trainings/my_certificates.html', context)