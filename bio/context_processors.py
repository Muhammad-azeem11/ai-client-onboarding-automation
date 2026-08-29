from .models import Bio

def bio_context(request):
    return {
        'bio': Bio.objects.first()
    }