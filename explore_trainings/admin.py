from django.contrib import admin
from .models import Training, TrainingContent, Enrollment, TrainingTest, TestQuestion, TestAttempt

class TrainingContentInline(admin.TabularInline):
    model = TrainingContent
    extra = 1
    fields = ['title', 'video_url', 'order', 'is_preview']
    ordering = ['order']

@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    list_display = ['title', 'language', 'level', 'is_paid', 'is_active', 'created_at']
    list_filter = ['language', 'level', 'is_paid', 'is_active']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [TrainingContentInline]

@admin.register(TrainingContent)
class TrainingContentAdmin(admin.ModelAdmin):
    list_display = ['title', 'training', 'order', 'is_preview', 'created_at']
    list_filter = ['is_preview', 'training']
    search_fields = ['title', 'training__title']
    ordering = ['training', 'order']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'training', 'enrolled_at')



class TestQuestionInline(admin.TabularInline):
    model = TestQuestion
    extra = 1

@admin.register(TrainingTest)
class TrainingTestAdmin(admin.ModelAdmin):
    list_display = ['title', 'training', 'passing_score', 'created_at']
    inlines = [TestQuestionInline]
    search_fields = ['title', 'training__title']

@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'training_test', 'score', 'passed', 'submitted_at']
    list_filter = ['passed', 'training_test']
    search_fields = ['user__username', 'training_test__training__title']
