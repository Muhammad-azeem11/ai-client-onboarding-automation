from django.shortcuts import render
from .models import Experience

def experience_list(request):
    context = {
        'experience': Experience.objects.all(),
    }
    return render(request, 'experience.html', context)
