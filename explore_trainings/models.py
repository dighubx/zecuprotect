from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User


LANGUAGE_CHOICES = [
    ('en', 'English'),
    ('hi', 'Hindi'),
    ('te', 'Telugu'),
]

LEVEL_CHOICES = [
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
]

class Training(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES)
    level = models.CharField(max_length=15, choices=LEVEL_CHOICES)
    
    is_paid = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    duration = models.CharField(max_length=50, help_text="e.g., 2 hours, 7 days")
    thumbnail = models.ImageField(upload_to='training_thumbnails/')
    video_preview_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title









class TrainingContent(models.Model):
    training = models.ForeignKey('Training', related_name='contents', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    video_url = models.URLField(blank=True, null=True)  # Keep this for external link
    video_file = models.FileField(upload_to='training_videos/', null=True, blank=True)  # ← New field
    order = models.PositiveIntegerField(default=0, help_text="Order of the module in the course")
    is_preview = models.BooleanField(default=False, help_text="Allow access without enrollment")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.training.title} - {self.title}"
    

class Enrollment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'training')

    def __str__(self):
        return f"{self.user.username} enrolled in {self.training.title}"
    


class TrainingTest(models.Model):
    training = models.OneToOneField(Training, on_delete=models.CASCADE, related_name='test')
    title = models.CharField(max_length=255)
    passing_score = models.IntegerField(default=50)  # Pass percentage
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Test for {self.training.title}"


class TestQuestion(models.Model):
    test = models.ForeignKey(TrainingTest, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_option = models.CharField(max_length=1, choices=[('A','A'), ('B','B'), ('C','C'), ('D','D')])

    def __str__(self):
        return self.question_text


class TestAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    training_test = models.ForeignKey(TrainingTest, on_delete=models.CASCADE)
    score = models.IntegerField()
    passed = models.BooleanField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.training_test.training.title} - {'Passed' if self.passed else 'Failed'}"


class CertificateInfo(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # NOT for login — just links info to user
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    date_of_birth = models.DateField()
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    country = models.CharField(max_length=50)
    postal_code = models.CharField(max_length=10)
    organization = models.CharField(max_length=100)
    job_title = models.CharField(max_length=100)

    def __str__(self):
        return self.full_name


