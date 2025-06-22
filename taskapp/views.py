from django.shortcuts import render

# Create your views here.
def home(request):
    """
    Render the home page with a list of tasks.
    """
    # For now, we will just render an empty page
    return render(request, 'home.html')