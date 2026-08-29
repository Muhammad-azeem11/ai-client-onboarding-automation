from projects.models import Project

Project.objects.all().delete()

projects_data = [
    {
        'title': 'Django Portfolio Website',
        'description': 'A full-featured personal portfolio website built with Django, featuring dynamic content management via Django Admin, responsive glassmorphic UI, smooth single-page scrolling, AI & Agentic AI showcase section, and Whitenoise static file serving. Deployed on PythonAnywhere.',
        'tech_stack': 'Python, Django, Tailwind CSS, SQLite, Whitenoise',
        'link': 'https://github.com/Muhammad-azeem11/portfolio_project1',
    },
    {
        'title': 'DecodeLabs Frontend Internship Portfolio',
        'description': 'A collection of frontend projects developed during the DecodeLabs internship programme. Covers responsive layouts, interactive UI components, JavaScript DOM manipulation, and modern CSS techniques built from real-world internship assignments.',
        'tech_stack': 'HTML, CSS, JavaScript',
        'link': 'https://github.com/Muhammad-azeem11/decodelabinerns',
    },
    {
        'title': 'Decode Labs Project 1',
        'description': 'First project submission for the DecodeLabs internship covering structured HTML, CSS styling patterns, and beginner-level JavaScript interactivity as part of a structured frontend development curriculum.',
        'tech_stack': 'HTML, CSS, JavaScript',
        'link': 'https://github.com/Muhammad-azeem11/decodelab-project1',
    },
    {
        'title': 'Python Portfolio Application',
        'description': 'An earlier Python-based portfolio application demonstrating backend web development skills, database integration, and server-side rendering. Foundation for the upgraded Django portfolio_project1.',
        'tech_stack': 'Python, Django',
        'link': 'https://github.com/Muhammad-azeem11/portfolio',
    },
    {
        'title': 'Decode Labs Internship Tasks',
        'description': 'Primary repository for DecodeLabs frontend internship tasks including HTML/CSS/JS exercises, mini-projects, and weekly assignments demonstrating progressive skill development throughout the internship.',
        'tech_stack': 'HTML, CSS, JavaScript',
        'link': 'https://github.com/Muhammad-azeem11/Decode-labs-intern',
    },
]

for p in projects_data:
    Project.objects.create(**p)

print('Projects updated:', Project.objects.count())
for p in Project.objects.all():
    print(' -', p.title)
