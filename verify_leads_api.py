"""
End-to-end API verification for the Client Lead Management System.
Uses Django's built-in test client â€” no running server needed.

Run:
    python verify_leads_api.py
"""
import os
import sys
import json
from datetime import date

import django

# â”€â”€ Bootstrap Django â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

PASSED = []
FAILED = []


def _result(label, ok, detail=''):
    sym = 'PASS' if ok else 'FAIL'
    print(f'  {sym}  {label}' + (f'  [{detail}]' if detail else ''))
    (PASSED if ok else FAILED).append(label)


def run_tests():
    User = get_user_model()

    # â”€â”€ Shared clients â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # Django test client has CSRF checks disabled by default (correct for unit tests)
    anon_client = Client()
    wh_client = Client()       # used for webhook â€” also CSRF-exempt endpoint

    print('\n=== Client Lead Management System â€” API Verification ===\n')

    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # SECTION 1: Portfolio contact form  POST /leads/submit/
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print('â”€â”€ SECTION 1: Contact Form Submission â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

    valid_payload = {
        'name': 'Test Client',
        'email': 'testclient@example.com',
        'phone': '+92 300 1234567',
        'service_type': 'full_stack',
        'budget_range': '1k_5k',
        'message': 'I need a full-stack Django application built for my startup.',
    }

    # T1: Valid submission â†’ 201
    r = anon_client.post(
        '/leads/submit/',
        data=json.dumps(valid_payload),
        content_type='application/json',
    )
    data = json.loads(r.content)
    ok = r.status_code == 201 and data.get('status') == 'success'
    lead_id = data.get('lead_id')
    _result('T1  Submit valid lead â†’ 201 Created', ok, f'status={r.status_code} lead_id={lead_id}')

    # T2: Short message â†’ 422
    r = anon_client.post(
        '/leads/submit/',
        data=json.dumps({'name': 'Alice', 'email': 'a@b.com', 'message': 'hi'}),
        content_type='application/json',
    )
    data = json.loads(r.content)
    ok = r.status_code == 422 and data.get('status') == 'error'
    _result('T2  Short message rejected â†’ 422', ok, f'status={r.status_code} errors={list(data.get("errors", {}).keys())}')

    # T3: Missing email â†’ 422
    r = anon_client.post(
        '/leads/submit/',
        data=json.dumps({'name': 'Bob', 'message': 'I have a great project for you to work on.'}),
        content_type='application/json',
    )
    data = json.loads(r.content)
    ok = r.status_code == 422 and 'email' in data.get('errors', {})
    _result('T3  Missing email rejected â†’ 422', ok, f'status={r.status_code}')

    # T4: Invalid JSON body â†’ 400
    r = anon_client.post(
        '/leads/submit/',
        data=b'NOT JSON',
        content_type='application/json',
    )
    ok = r.status_code == 400
    _result('T4  Invalid JSON body â†’ 400', ok, f'status={r.status_code}')

    # T5: GET to submit endpoint â†’ 405
    r = anon_client.get('/leads/submit/')
    ok = r.status_code == 405
    _result('T5  GET to submit â†’ 405 Method Not Allowed', ok, f'status={r.status_code}')

    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # SECTION 2: Webhook  POST /leads/webhook/new-lead/
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print('\nâ”€â”€ SECTION 2: Webhook â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

    wh_payload = {
        'name': 'Webhook Lead',
        'email': 'webhook@example.com',
        'service_type': 'agentic_ai',
        'message': 'Interested in AI workflow automation for my business operations.',
    }

    # T6: Correct token â†’ 201
    r = wh_client.post(
        '/leads/webhook/new-lead/',
        data=json.dumps(wh_payload),
        content_type='application/json',
        HTTP_AUTHORIZATION='Bearer change-me-in-production',
    )
    data = json.loads(r.content)
    ok = r.status_code == 201 and data.get('status') == 'success'
    wh_lead_id = data.get('lead_id')
    _result('T6  Webhook valid token â†’ 201 Created', ok, f'status={r.status_code} lead_id={wh_lead_id}')

    # T7: Wrong token â†’ 401
    r = wh_client.post(
        '/leads/webhook/new-lead/',
        data=json.dumps(wh_payload),
        content_type='application/json',
        HTTP_AUTHORIZATION='Bearer wrong-secret',
    )
    ok = r.status_code == 401
    _result('T7  Webhook wrong token â†’ 401', ok, f'status={r.status_code}')

    # T8: No token â†’ 401
    r = wh_client.post(
        '/leads/webhook/new-lead/',
        data=json.dumps(wh_payload),
        content_type='application/json',
    )
    ok = r.status_code == 401
    _result('T8  Webhook no token â†’ 401', ok, f'status={r.status_code}')

    # T9: Webhook â€” missing required field â†’ 422
    r = wh_client.post(
        '/leads/webhook/new-lead/',
        data=json.dumps({'name': 'Ghost'}),
        content_type='application/json',
        HTTP_AUTHORIZATION='Bearer change-me-in-production',
    )
    ok = r.status_code == 422
    _result('T9  Webhook missing fields â†’ 422', ok, f'status={r.status_code}')

    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # SECTION 3: Admin CRUD API (authenticated)
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print('\nâ”€â”€ SECTION 3: Admin CRUD API â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€')

    # T10: Unauthenticated list â†’ 401 JSON
    r = anon_client.get('/leads/api/leads/')
    try:
        resp_data = json.loads(r.content)
        is_json = resp_data.get('status') == 'error'
    except Exception:
        is_json = False
    ok = r.status_code == 401 and is_json
    _result('T10 Unauthenticated list â†’ 401 JSON', ok, f'status={r.status_code}')

    # Create superuser for authenticated tests
    test_user, created = User.objects.get_or_create(
        username='_verify_admin_',
        defaults={'is_staff': True, 'is_superuser': True},
    )
    if created:
        test_user.set_password('_verify_pass_')
        test_user.save()

    admin_client = Client()
    admin_client.force_login(test_user)

    # T11: Authenticated list â†’ 200
    r = admin_client.get('/leads/api/leads/')
    try:
        resp_data = json.loads(r.content)
        ok = r.status_code == 200 and resp_data.get('status') == 'success' and 'leads' in resp_data
        count = resp_data.get('count', '?')
    except Exception:
        ok = False
        count = '?'
    _result('T11 Authenticated list â†’ 200', ok, f'status={r.status_code} count={count}')

    if lead_id:
        # T12: Get single lead â†’ 200
        r = admin_client.get(f'/leads/api/leads/{lead_id}/')
        try:
            resp_data = json.loads(r.content)
            ok = r.status_code == 200 and resp_data.get('status') == 'success'
        except Exception:
            ok = False
        _result(f'T12 Get lead pk={lead_id} â†’ 200', ok, f'status={r.status_code}')

        # T13: Get non-existent lead â†’ 404
        r = admin_client.get('/leads/api/leads/999999/')
        ok = r.status_code == 404
        _result('T13 Get missing lead â†’ 404', ok, f'status={r.status_code}')

        # T14: Update lead status â†’ 200
        r = admin_client.patch(
            f'/leads/api/leads/{lead_id}/status/',
            data=json.dumps({'status': 'contacted'}),
            content_type='application/json',
        )
        try:
            resp_data = json.loads(r.content)
            ok = r.status_code == 200 and resp_data.get('lead', {}).get('status') == 'contacted'
        except Exception:
            ok = False
        _result('T14 Update lead status â†’ 200', ok, f'status={r.status_code}')

        # T15: Invalid status value â†’ 422
        r = admin_client.patch(
            f'/leads/api/leads/{lead_id}/status/',
            data=json.dumps({'status': 'nonexistent'}),
            content_type='application/json',
        )
        ok = r.status_code == 422
        _result('T15 Invalid status value â†’ 422', ok, f'status={r.status_code}')

        # T16: Create task â†’ 201
        task_payload = {
            'lead': lead_id,
            'title': 'Send introductory email',
            'priority': 'high',
            'status': 'pending',
            'due_date': str(date.today()),
            'details': 'Send a personalised welcome email with portfolio highlights.',
        }
        r = admin_client.post(
            '/leads/api/tasks/',
            data=json.dumps(task_payload),
            content_type='application/json',
        )
        try:
            resp_data = json.loads(r.content)
            ok = r.status_code == 201 and resp_data.get('status') == 'success'
            task_id = resp_data.get('task', {}).get('id')
        except Exception:
            ok = False
            task_id = None
        _result('T16 Create task â†’ 201', ok, f'status={r.status_code} task_id={task_id}')

        if task_id:
            # T17: Get task detail â†’ 200
            r = admin_client.get(f'/leads/api/tasks/{task_id}/')
            try:
                resp_data = json.loads(r.content)
                ok = r.status_code == 200 and resp_data.get('status') == 'success'
            except Exception:
                ok = False
            _result(f'T17 Get task pk={task_id} â†’ 200', ok, f'status={r.status_code}')

            # T18: Update task â†’ 200
            r = admin_client.patch(
                f'/leads/api/tasks/{task_id}/update/',
                data=json.dumps({'status': 'done', 'title': 'Email sent and follow-up noted'}),
                content_type='application/json',
            )
            try:
                resp_data = json.loads(r.content)
                ok = r.status_code == 200 and resp_data.get('task', {}).get('status') == 'done'
            except Exception:
                ok = False
            _result('T18 Update task status â†’ 200', ok, f'status={r.status_code}')

            # T19: Delete task â†’ 200
            r = admin_client.delete(f'/leads/api/tasks/{task_id}/delete/')
            ok = r.status_code == 200
            _result(f'T19 Delete task pk={task_id} â†’ 200', ok, f'status={r.status_code}')

        # T20: Delete lead (cascades tasks) â†’ 200
        r = admin_client.delete(f'/leads/api/leads/{lead_id}/delete/')
        ok = r.status_code == 200
        _result(f'T20 Delete lead pk={lead_id} â†’ 200', ok, f'status={r.status_code}')

    # â”€â”€ Cleanup temp admin user â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    if created:
        test_user.delete()

    # Also clean up webhook lead
    if wh_lead_id:
        try:
            from leads.models import Lead
            Lead.objects.filter(pk=wh_lead_id).delete()
        except Exception:
            pass

    # â”€â”€ Summary â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print(f'\n{"=" * 55}')
    print(f'Results: {len(PASSED)} passed / {len(FAILED)} failed out of {len(PASSED) + len(FAILED)} tests')
    if FAILED:
        print('FAILED:', ', '.join(FAILED))
    else:
        print('All tests passed! âœ“')


if __name__ == '__main__':
    run_tests()

