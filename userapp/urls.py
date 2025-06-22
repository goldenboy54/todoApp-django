from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
     path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='userapp/password_reset.html',
        email_template_name='userapp/password_reset_email.html',
        success_url='/users/password_reset_done/'
    ), name='password_reset'),
    
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(
        template_name='userapp/password_reset_done.html'), name='password_reset_done'),
]
