"""
Verification script for automatic email notifications and auto-task creation.

Run:
    python verify_email_notifications.py
"""
import os
import sys
import json
import django

# Bootstrap Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.test import Client
from django.core import mail
from django.conf import settings
from leads.models import Lead, Task

PASSED = []
FAILED = []

def check(label, ok, detail=''):
    sym = 'PASS' if ok else 'FAIL'
    suffix = f'  [{detail}]' if detail else ''
    safe_text = f'  {sym}  {label}{suffix}'.encode('ascii', 'replace').decode('ascii')
    print(safe_text)
    (PASSED if ok else FAILED).append(label)


print('\n=== Email Notification & Auto-Task Creation Verification ===\n')

# Uselocallocmem backend for testing email capture
settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
mail.outbox = []

client = Client()

payload = {
    'name': 'Sophia Martinez',
    'email': 'sophia.m@enterprise.io',
    'phone': '+1 312 555 0188',
    'service_type': 'agentic_ai',
    'budget_range': '5k_10k',
    'message': 'We need an automated AI workflow agent integrated with our Django platform.',
}

# 1. Submit lead via form POST
r = client.post(
    '/leads/submit/',
    data=json.dumps(payload),
    content_type='application/json',
)

check('Submission status code 201', r.status_code == 201, f'status={r.status_code}')
data = json.loads(r.content)
lead_id = data.get('lead_id')
check('Response contains valid lead_id', bool(lead_id), f'lead_id={lead_id}')

# 2. Check Lead created in DB
try:
    lead = Lead.objects.get(pk=lead_id)
    check('Lead saved in SQLite DB', True, f'pk={lead.pk} name={lead.name}')
except Lead.DoesNotExist:
    check('Lead saved in SQLite DB', False, f'Lead #{lead_id} missing')
    lead = None

# 3. Check Task automatically created for this lead
if lead:
    tasks = list(Task.objects.filter(lead=lead))
    check('Automatic task created for lead', len(tasks) == 1, f'task_count={len(tasks)}')
    if tasks:
        task = tasks[0]
        check('Task priority is high', task.priority == 'high', f'priority={task.priority}')
        check('Task status is pending', task.status == 'pending', f'status={task.status}')
        check('Task title mentions lead name', lead.name in task.title, f'title={task.title}')

# 4. Check Email sent to mail.outbox
check('Email notification dispatched', len(mail.outbox) == 1, f'outbox_count={len(mail.outbox)}')

if mail.outbox:
    email = mail.outbox[0]
    target_recipient = getattr(settings, 'LEADS_NOTIFICATION_EMAIL', 'muhammadazeemzahid1@gmail.com')
    check('Email sent to muhammadazeemzahid1@gmail.com', target_recipient in email.to, f'recipients={email.to}')
    check('Email subject contains client name', 'Sophia Martinez' in email.subject, f'subject={email.subject}')
    check('Email body contains client email', 'sophia.m@enterprise.io' in email.body, 'found email in body')
    check('Email body contains service type', 'Agentic AI' in email.body, 'found service in body')
    check('Email body contains project message', 'automated AI workflow' in email.body, 'found message in body')
    check('Email has HTML alternative', len(email.alternatives) == 1 and email.alternatives[0][1] == 'text/html', 'HTML alternative present')

# Cleanup test records
if lead_id:
    Lead.objects.filter(pk=lead_id).delete()

print(f'\n{"=" * 60}')
print(f'Email Verification Results: {len(PASSED)} passed / {len(FAILED)} failed out of {len(PASSED)+len(FAILED)} checks')
if not FAILED:
    print('All Email & Auto-Task Verification Checks PASSED! [OK]')
else:
    print('FAILED checks:', ', '.join(FAILED))

