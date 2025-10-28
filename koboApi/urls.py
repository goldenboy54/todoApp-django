from django.urls import path
from . import views

app_name = "koboApi"

urlpatterns = [
    # make it the app's home — you can mount the app at project root
    path("", views.kobo_home, name="kobo_home"),
]