from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm
from django.db import models
from django.contrib.auth.views import LoginView
from django.contrib.auth.views import LogoutView
from .models import UserProfile
from .forms import UserRegisterForm, UserProfileForm
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


from django.contrib.auth import login
from .forms import UserRegisterForm

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Automatically log in the user
            messages.success(request, f'Account created for {user.username}! You are now logged in.')
            return redirect('task_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def task_list(request):
    # Get category and search query from GET parameters
    category = request.GET.get('category', '')
    search_query = request.GET.get('search', '')

    # Base queryset: tasks for the logged-in user
    tasks = Task.objects.filter(user=request.user)

    # Apply category filter
    if category:
        tasks = tasks.filter(category=category)

    # Apply search filter
    if search_query:
        tasks = tasks.filter(
            models.Q(title__icontains=search_query) |
            models.Q(description__icontains=search_query)
        )

    # Split tasks into to-do and done
    todo_tasks = tasks.filter(done=False).order_by('-priority', 'deadline')
    done_tasks = tasks.filter(done=True).order_by('-priority', 'deadline')

    # Pass category choices for the filter dropdown
    category_choices = Task.CATEGORY_CHOICES

    return render(request, 'todo/task_list.html', {
        'todo_tasks': todo_tasks,
        'done_tasks': done_tasks,
        'category_choices': category_choices,
        'selected_category': category,
        'search_query': search_query
    })

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('task_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TaskForm()
    return render(request, 'todo/task_form.html', {'form': form})

@login_required
def task_edit(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('task_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TaskForm(instance=task)
    return render(request, 'todo/task_form.html', {'form': form, 'task': task})

@login_required
def task_toggle(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.done = not task.done
        task.save()
        messages.success(request, f'Task marked as {"done" if task.done else "undone"}.')
    return redirect('task_list')

@login_required
def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully!')
    return redirect('task_list')

from django.contrib.auth.models import User

@login_required
def profile_view(request):
    profile = request.user.profile
    return render(request, 'registration/profile.html', {'profile': profile})

@login_required
def profile_edit(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile_view')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'registration/profile_edit.html', {'form': form})

@login_required
def profile_delete(request):
    if request.method == 'POST':
        user = request.user
        user.delete()  # Deletes both User and UserProfile (due to CASCADE)
        messages.success(request, 'Your account has been deleted.')
        return redirect('login')
    return render(request, 'registration/profile_delete.html')


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def post(self, request, *args, **kwargs):
        # Rate limiting: Allow max 5 attempts per session
        login_attempts = request.session.get('login_attempts', 0)
        if login_attempts >= 5:
            messages.error(request, 'Too many login attempts. Please try again later.')
            return self.render_to_response(self.get_context_data())
        
        response = super().post(request, *args, **kwargs)
        if not self.request.user.is_authenticated:
            request.session['login_attempts'] = login_attempts + 1
            request.session.set_expiry(300)  # Reset attempts after 5 minutes
        else:
            request.session['login_attempts'] = 0  # Reset on successful login
        return response
    


class CustomLogoutView(LogoutView):
    template_name = 'registration/logout.html'

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        messages.success(request, 'You have been successfully logged out.')
        return response



@login_required
@require_POST
def toggle_theme(request):
    profile = request.user.profile
    data = json.loads(request.body)
    theme = data.get('theme', 'light')
    if theme in ['light', 'dark']:
        profile.theme = theme
        profile.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'Invalid theme'}, status=400)


def group_members(request):
  return render(request, 'todo/group_members.html')
