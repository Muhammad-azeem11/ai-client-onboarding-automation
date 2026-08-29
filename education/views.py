from django.shortcuts import render
from .models import Education

def education_list(request):
    context = {
        'education': Education.objects.all(),
    }
    return render(request, 'education.html', context)
