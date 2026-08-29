from django.shortcuts import render
from .models import Skill

def skills_list(request):
    context = {
        'skills': Skill.objects.all(),
    }
    return render(request, 'skills.html', context)
