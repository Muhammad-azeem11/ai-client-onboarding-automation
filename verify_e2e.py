"""
Full E2E integration test - simulates browser form submission flow.
"""
import os, sys, django, json
os.environ['DJANGO_SETTINGS_MODULE'] = 'portfolio.settings'
sys.path.insert(0, '.')
django.setup()

from django.test import Client

PASSED = []
FAILED = []

def check(label, ok, detail=''):
    sym = 'PASS' if ok else 'FAIL'
    suffix = f'  [{detail}]' if detail else ''
    print(f'  {sym}  {label}{suffix}')
    (PASSED if ok else FAILED).append(label)

print('\n=== Full E2E Integration Test: Browser Simulation ===\n')

# Django test client (CSRF checks disabled, as is correct for unit/integration tests)
# In production, Django CSRF middleware handles this automatically via browser cookies.
c = Client()

# ---- Step 1: Load the page -----------------------------------------------
r = c.get('/leads/')
check('GET /leads/ returns 200', r.status_code == 200, f'status={r.status_code}')
content = r.content.decode()
check('Page has inquiry form HTML', 'lead-form' in content)
check('Page loads lead_form.js', 'lead_form.js' in content)
check('Page has Hire Me in nav', 'Hire Me' in content)

# ---- Step 2: Valid AJAX form submission -----------------------------------
payload = {
    'name': 'E2E Integration Client',
    'email': 'e2e-integration@example.com',
    'phone': '+92 333 0000000',
    'service_type': 'agentic_ai',
    'budget_range': '5k_10k',
    'message': 'Build an AI-powered agentic workflow automation system for my startup.',
}
r = c.post(
    '/leads/submit/',
    data=json.dumps(payload),
    content_type='application/json',
    HTTP_X_REQUESTED_WITH='XMLHttpRequest',  # marks as AJAX
)
try:
    data = json.loads(r.content)
    check('Valid form POST returns 201', r.status_code == 201,
          f'status={r.status_code}')
    check('Response has success status', data.get('status') == 'success',
          f'body={data}')
    check('Response has lead_id', bool(data.get('lead_id')),
          f'lead_id={data.get("lead_id")}')
    check('Response has success message', bool(data.get('message')),
          f'msg={data.get("message", "")[:60]}')
    lead_id = data.get('lead_id')
except Exception as e:
    check('Valid form POST returns 201', False, str(e))
    lead_id = None

# ---- Step 3: Client-side validation would catch this, backend double-checks
r = c.post(
    '/leads/submit/',
    data=json.dumps({'name': 'Alice', 'email': 'a@b.com', 'service_type': 'api', 'message': 'short'}),
    content_type='application/json',
)
try:
    data = json.loads(r.content)
    check('Short message rejected with 422', r.status_code == 422,
          f'status={r.status_code}')
    check('Response has field-level errors JSON', 'errors' in data,
          f'errors keys={list(data.get("errors", {}).keys())}')
except Exception as e:
    check('Short message rejected with 422', False, str(e))

# ---- Step 4: Missing required fields
r = c.post(
    '/leads/submit/',
    data=json.dumps({'message': 'This message has no name or email attached to it.'}),
    content_type='application/json',
)
try:
    data = json.loads(r.content)
    check('Missing name+email rejected 422', r.status_code == 422, f'status={r.status_code}')
    has_name_err = 'name' in data.get('errors', {})
    has_email_err = 'email' in data.get('errors', {})
    check('Errors include missing email field', has_email_err,
          f'errors={list(data.get("errors", {}).keys())}')
except Exception as e:
    check('Missing name+email rejected 422', False, str(e))

# ---- Step 5: Invalid JSON body
r = c.post('/leads/submit/', data=b'NOT JSON', content_type='application/json')
check('Invalid JSON body returns 400', r.status_code == 400, f'status={r.status_code}')

# ---- Step 6: GET not allowed on submit endpoint
r = c.get('/leads/submit/')
check('GET /leads/submit/ returns 405', r.status_code == 405, f'status={r.status_code}')

# ---- Step 7: Lead created correctly in DB --------------------------------
if lead_id:
    from leads.models import Lead
    try:
        lead = Lead.objects.get(pk=lead_id)
        check('Lead saved to SQLite DB', True, f'pk={lead.pk} name={lead.name}')
        check('Lead source = portfolio_form', lead.source == 'portfolio_form',
              f'source={lead.source}')
        check('Lead status = new (default)', lead.status == 'new',
              f'status={lead.status}')
        lead.delete()
        check('Test lead cleaned up from DB', True, f'pk={lead_id} deleted')
    except Lead.DoesNotExist:
        check('Lead saved to SQLite DB', False, f'pk={lead_id} not found')

# ---- Summary -------------------------------------------------------------
print(f'\n{"=" * 54}')
print(f'E2E Results: {len(PASSED)} passed / {len(FAILED)} failed out of {len(PASSED)+len(FAILED)} tests')
if not FAILED:
    print('All E2E integration tests passed! Browser simulation successful.')
else:
    print('FAILED tests:', ', '.join(FAILED))
