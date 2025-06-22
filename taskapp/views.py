from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Count 
from .models import Task
from .forms import TaskForm

@login_required
def dashboard(request):
    user = request.user
    tasks = Task.objects.filter(user=user).order_by('due_date')
    # Filter tasks based on status
    status = request.GET.get('status')
    if status == 'completed':
        tasks = tasks.filter(completed=True)
    elif status == 'pending':
        tasks = tasks.filter(completed=False)
    elif status == 'overdue':
        tasks = tasks.filter(completed=False, due_date__lt=timezone.now())
    
    # Count tasks for the dashboard
    total_tasks = Task.objects.filter(user=user).count()
    completed_tasks = Task.objects.filter(user=user, completed=True).count()
    pending_tasks = Task.objects.filter(user=user, completed=False).count()
    overdue_tasks = Task.objects.filter(user=user, completed=False, due_date__lt=timezone.now()).count()

    # Prepare context for rendering
    context = {
        'tasks': tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'overdue_tasks': overdue_tasks,
        'status': status,
    }

    return render(request, 'taskapp/dashboard.html', context)

@login_required
def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('task-dashboard')
    else:
        form = TaskForm()
    return render(request, 'taskapp/task_form.html', {'form': form})

@login_required
def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task-dashboard')
    else:
        form = TaskForm(instance=task)
    return render(request, 'taskapp/task_form.html', {'form': form})

@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('task-dashboard')
    return render(request, 'taskapp/confirm_delete.html', {'task': task})

@login_required
def toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect('task-dashboard')
