from django import forms
from .models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date', 'priority']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }
    '''
            labels = {
            'title': 'Task Title',
            'description': 'Task Description',
            'due_date': 'Due Date',
            'priority': 'Priority Level',
        } 
        help_texts = {
            'title': 'Enter a brief title for the task.',
            'description': 'Provide a detailed description of the task.',
            'due_date': 'Select the date by which the task should be completed.',
            'priority': 'Select the priority level of the task.',
        }
        error_messages = {
            'title': {
                'required': 'This field is required.',
                'max_length': 'Title cannot exceed 255 characters.',
            },
            'due_date': {
                'invalid': 'Enter a valid date in YYYY-MM-DD format.',
            },
        }
        # Custom validation can be added here if needed
    '''
