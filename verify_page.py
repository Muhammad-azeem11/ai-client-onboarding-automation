import os, django, sys
os.environ['DJANGO_SETTINGS_MODULE'] = 'portfolio.settings'
sys.path.insert(0, '.')
django.setup()

from django.test import Client
c = Client()
r = c.get('/leads/')
content = r.content.decode()

checks = [
    ('Inquiry page renders 200', r.status_code == 200),
    ('Has lead form', 'lead-form' in content),
    ('Has nav Hire Me link', 'Hire Me' in content),
    ('Has service list', 'Full-Stack Web Development' in content),
    ('Has process steps', 'Submit Inquiry' in content),
    ('Has lead_form.js script', 'lead_form.js' in content),
    ('Has success state div', 'form-success' in content),
    ('Has budget pills', 'budget-pill' in content),
    ('Has char counter', 'char-counter' in content),
    ('Has global error banner', 'form-global-error' in content),
    ('Has send-another button', 'send-another-btn' in content),
    ('Has direct contact sidebar', 'Direct Contact' in content),
]

all_ok = True
for label, ok in checks:
    sym = 'PASS' if ok else 'FAIL'
    print(f'  {sym}  {label}')
    if not ok:
        all_ok = False

print()
print('Result:', 'All page checks passed!' if all_ok else 'SOME CHECKS FAILED')
