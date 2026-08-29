import os
import django
import sys
import json
from django.test import Client

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')
os.environ['N8N_WEBHOOK_URL'] = 'http://localhost:5678/webhook/client-lead-v9'
django.setup()

c = Client()
data = {
    'name': 'Alexander Wright',
    'email': 'alexander.wright@apex-logistics.global',
    'phone': '+1 (415) 890-1234',
    'company': 'Apex Global Logistics',
    'service_type': 'agentic_ai',
    'budget_range': '10k_plus',
    'deadline': '2026-10-31',
    'message': 'We require an end-to-end intelligent logistics and routing agent system. The solution must integrate directly with our legacy ERP endpoints, process incoming supplier telemetry in real-time, generate automated weekly performance summaries, and notify dispatchers via custom webhooks whenever delays exceed critical thresholds.'
}

print("Submitting lead to Django view...")
response = c.post('/leads/submit/', data=json.dumps(data), content_type='application/json')
print(f"Status: {response.status_code}")
print(f"Response: {response.content}")
