"""
Form definitions for Lead validation.
Used by both the API views and the optional HTML form.
"""
from django import forms

from .models import Lead, Task


class LeadForm(forms.ModelForm):
    """
    Validates inbound lead data from the portfolio contact form or webhook.
    All fields use maxlength constraints consistent with the model.
    """

    class Meta:
        model = Lead
        fields = [
            'name',
            'email',
            'phone',
            'company',
            'service_type',
            'budget_range',
            'deadline',
            'message',
        ]

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 2:
            raise forms.ValidationError('Name must be at least 2 characters.')
        return name

    def clean_message(self):
        message = self.cleaned_data.get('message', '').strip()
        if len(message) < 10:
            raise forms.ValidationError('Message must be at least 10 characters.')
        if len(message) > 5000:
            raise forms.ValidationError('Message must not exceed 5000 characters.')
        return message

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and len(phone) > 30:
            raise forms.ValidationError('Phone number must not exceed 30 characters.')
        return phone


class TaskForm(forms.ModelForm):
    """Validates task creation/update data."""

    class Meta:
        model = Task
        fields = ['lead', 'title', 'priority', 'status', 'due_date', 'details']

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise forms.ValidationError('Task title must be at least 3 characters.')
        return title
