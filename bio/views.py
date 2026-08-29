from django.shortcuts import render
from .models import Bio
from skills.models import Skill
from experience.models import Experience
from projects.models import Project
from education.models import Education

def home(request):
    context = {
        'bio': Bio.objects.first(),
        'skills': Skill.objects.all(),
        'experience': Experience.objects.all(),
        'projects': Project.objects.all(),
        'education': Education.objects.all(),
    }
    return render(request, 'bio.html', context)