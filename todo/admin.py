from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'done', 'created_date', 'deadline', 'category', 'priority', 'user')
    list_filter = ('done', 'category', 'priority', 'user')
    search_fields = ('title', 'description')