from django.urls import path
from . import views
urlpatterns = [
    # URL for the home page
    path('', views.home, name='home'),

]