from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.views import PasswordResetView
from django.shortcuts import render, redirect
from .forms import RegisterForm
from django.contrib import messages

from django.shortcuts import render

def home(request):
    return render(request, 'home.html')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('task-dashboard')
    else:
        form = RegisterForm()
    return render(request, 'userapp/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('task-dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'userapp/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')
