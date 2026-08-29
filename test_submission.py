import os
import django
from django.test import Client
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')
django.setup()

c = Client()
payload = {
    'name': 'Test Client',
    'email': 'client@example.com',
    'phone': '+123456789',
    'company': 'Acme Corp',
    'service_type': 'agentic_ai',
    'budget_range': '10k_plus',
    'deadline': '2026-12-31',
    'message': 'This is a project description that exceeds ten characters.'
}

response = c.post('/leads/submit/', data=json.dumps(payload), content_type='application/json')
print('Status:', response.status_code)
print('Response:', response.json())
