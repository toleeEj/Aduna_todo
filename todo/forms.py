from django import forms
from .models import Task

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile

class TaskForm(forms.ModelForm):
    deadline = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        help_text="Select a future date and time (optional)."
    )

    class Meta:
        model = Task
        fields = ['title', 'description', 'deadline', 'category', 'priority']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'category': forms.Select(),
            'priority': forms.Select(),
        }
        help_texts = {
            'title': "Enter a brief task title (required).",
            'description': "Add details about the task (optional).",
            'category': "Choose a category for the task.",
            'priority': "Set the task priority."
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'email', 'theme']
        help_texts = {
            'full_name': "Enter your full name (optional).",
            'email': "Enter your email address (optional).",
            'theme': "Choose your preferred theme."
        }
        widgets = {
            'theme': forms.Select(),
        }


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Enter a valid email address.")

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        help_texts = {
            'username': "Enter a unique username.",
            'password1': "Your password must contain at least 8 characters.",
            'password2': "Enter the same password as above, for confirmation."
        }