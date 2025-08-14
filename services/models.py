from django.db import models

class Service(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    short_description = models.TextField()
    long_description = models.TextField()
    icon = models.CharField(max_length=100, blank=True)  # FontAwesome
    hero_image = models.ImageField(upload_to='services/hero/', blank=True, null=True)
    brochure_pdf = models.FileField(upload_to='pdfs/', blank=True, null=True)
    show_on_homepage = models.BooleanField(default=False)

    def __str__(self):
        return self.title

class ServiceFeature(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='features')
    title = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.service.title} - {self.title}"

class ServiceStep(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='steps')
    step_number = models.IntegerField()
    title = models.CharField(max_length=255)
    description = models.TextField()

    class Meta:
        ordering = ['step_number']

    def __str__(self):
        return f"{self.service.title} - Step {self.step_number}"

class ServiceFAQ(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=255)
    answer = models.TextField()

    def __str__(self):
        return f"{self.service.title} - FAQ"



class ServiceContact(models.Model):
    service = models.ForeignKey('Service', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.service.title}"
    