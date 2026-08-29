from django.shortcuts import render
from .models import Project

def projects_list(request):
    context = {
        'projects': Project.objects.all(),
    }
    return render(request, 'projects.html', context)
