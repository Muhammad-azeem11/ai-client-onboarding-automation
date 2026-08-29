"""
API views for the Client Lead Management System.

Endpoints:
    POST   /leads/submit/                  - Portfolio contact form submission (CSRF protected).
    POST   /leads/webhook/new-lead/        - External webhook to create a lead (CSRF-exempt, token-authenticated).

    GET    /leads/api/leads/               - List all leads (admin-authenticated JSON).
    GET    /leads/api/leads/<pk>/          - Retrieve a single lead.
    PATCH  /leads/api/leads/<pk>/status/   - Update lead status.
    DELETE /leads/api/leads/<pk>/delete/   - Delete a lead.

    POST   /leads/api/tasks/               - Create a task linked to a lead.
    GET    /leads/api/tasks/<pk>/          - Retrieve a single task.
    PATCH  /leads/api/tasks/<pk>/update/   - Update a task.
    DELETE /leads/api/tasks/<pk>/delete/   - Delete a task.

All API views return JSON. All CRUD endpoints require an authenticated admin session.
"""

from datetime import timedelta
from functools import wraps
import json
import logging
import os

from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_GET, require_POST

from .forms import LeadForm, TaskForm
from .models import Lead, Task
from .notifications import send_lead_email_notification, whatsapp_notifier


logger = logging.getLogger(__name__)


def admin_required_json(view_func):
    """
    Decorator for API views that require staff/admin authentication.
    Returns 401 JSON instead of redirecting to the HTML admin login page.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return JsonResponse(
                {'status': 'error', 'message': 'Authentication required.'},
                status=401,
            )
        return view_func(request, *args, **kwargs)
    return _wrapped_view



# ── Inquiry Page View ───────────────────────────────────────────────────────────────────────────────

def inquiry_page(request):
    """
    GET /leads/
    Renders the client inquiry / hire-me page.
    Passes rich context for the services sidebar and process timeline.
    """
    services = [
        {
            'icon': 'fa-solid fa-layer-group',
            'name': 'Full-Stack Web Development',
            'desc': 'Django, REST APIs, React, Tailwind CSS',
        },
        {
            'icon': 'fa-solid fa-robot',
            'name': 'Agentic AI / LLM Integration',
            'desc': 'RAG pipelines, Ollama, LangChain, OpenAI',
        },
        {
            'icon': 'fa-solid fa-gears',
            'name': 'Workflow Automation',
            'desc': 'n8n, Make.com, Python scripts, webhooks',
        },
        {
            'icon': 'fa-solid fa-plug',
            'name': 'API Development & Integration',
            'desc': 'REST, webhooks, third-party integrations',
        },
        {
            'icon': 'fa-solid fa-magnifying-glass-chart',
            'name': 'Consulting / Code Review',
            'desc': 'Architecture, performance, best practices',
        },
    ]

    process_steps = [
        {'num': '1', 'color': 'sky',     'title': 'Submit Inquiry',    'desc': 'Fill in the form with your project details.'},
        {'num': '2', 'color': 'indigo',  'title': 'Discovery Call',    'desc': 'We discuss scope, timeline and requirements.'},
        {'num': '3', 'color': 'purple',  'title': 'Proposal & Quote',  'desc': 'You receive a clear deliverables and pricing plan.'},
        {'num': '4', 'color': 'emerald', 'title': 'Build & Deliver',   'desc': 'Development begins with regular updates.'},
    ]

    return render(request, 'leads/inquiry.html', {
        'services': services,
        'process_steps': process_steps,
        'page_title': 'Hire Me | Client Lead Inquiry',
    })


# ── Helpers ───────────────────────────────────────────────────────────────────

def send_n8n_webhook(lead) -> bool:
    """
    Dispatches outbound lead data payload to n8n webhook endpoint via HTTP POST.
    Reads webhook URL from N8N_WEBHOOK_URL environment variable.
    """
    webhook_url = os.environ.get('N8N_WEBHOOK_URL', '').strip()
    if not webhook_url:
        logger.debug("N8N_WEBHOOK_URL environment variable not configured. Skipping n8n webhook.")
        return False

    import urllib.request

    payload = json.dumps(_lead_to_dict(lead)).encode('utf-8')
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            'Content-Type': 'application/json',
            'User-Agent': 'Django-Lead-System/1.0',
        },
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            logger.info("Successfully dispatched lead #%s to n8n webhook (HTTP %d)", lead.pk, response.status)
            return True
    except Exception as e:
        logger.error("Failed to send lead #%s to n8n webhook: %s", lead.pk, e)
        return False


def _parse_json(request) -> tuple[dict | None, JsonResponse | None]:
    """
    Safely parses a JSON request body.
    Returns (data_dict, None) on success or (None, error_response) on failure.
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
        if not isinstance(data, dict):
            return None, JsonResponse(
                {'status': 'error', 'message': 'Request body must be a JSON object.'},
                status=400,
            )
        return data, None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse(
            {'status': 'error', 'message': 'Invalid JSON in request body.'},
            status=400,
        )


def _lead_to_dict(lead: Lead) -> dict:
    """Serialises a Lead instance to a JSON-safe dictionary."""
    return {
        'id': lead.pk,
        'name': lead.name,
        'email': lead.email,
        'phone': lead.phone,
        'company': lead.company,
        'service_type': lead.service_type,
        'service_type_display': lead.get_service_type_display(),
        'budget_range': lead.budget_range,
        'budget_range_display': lead.get_budget_range_display(),
        'deadline': lead.deadline.isoformat() if lead.deadline else None,
        'message': lead.message,
        'status': lead.status,
        'status_display': lead.get_status_display(),
        'source': lead.source,
        'source_display': lead.get_source_display(),
        'notes': lead.notes,
        'created_at': lead.created_at.isoformat(),
        'updated_at': lead.updated_at.isoformat(),
        'tasks': [_task_to_dict(t) for t in lead.tasks.all()],
    }


def _task_to_dict(task: Task) -> dict:
    """Serialises a Task instance to a JSON-safe dictionary."""
    return {
        'id': task.pk,
        'lead_id': task.lead_id,
        'title': task.title,
        'details': task.details,
        'priority': task.priority,
        'priority_display': task.get_priority_display(),
        'status': task.status,
        'status_display': task.get_status_display(),
        'due_date': task.due_date.isoformat() if task.due_date else None,
        'created_at': task.created_at.isoformat(),
        'updated_at': task.updated_at.isoformat(),
    }


# ── Portfolio Contact Form Submission (CSRF protected) ────────────────────────

@require_POST
@csrf_protect
def submit_lead(request):
    """
    POST /leads/submit/

    Accepts either:
        - JSON body: Content-Type: application/json
        - Standard form POST: Content-Type: application/x-www-form-urlencoded

    Validates input, persists the Lead to SQLite, triggers email and WhatsApp
    notifications, and dispatches the payload to n8n via webhook.
    """
    content_type = request.content_type or ''

    if 'application/json' in content_type:
        data, err = _parse_json(request)
        if err:
            return err
        form = LeadForm(data)
    else:
        form = LeadForm(request.POST)

    if form.is_valid():
        lead = form.save(commit=False)
        lead.source = 'portfolio_form'
        lead.save()
        logger.info('New lead submitted: %s <%s>', lead.name, lead.email)

        # Auto-create initial follow-up task
        task = Task.objects.create(
            lead=lead,
            title=f"Follow up with {lead.name}",
            details=f"Inquiry received regarding {lead.get_service_type_display()}. Initial response due within 24 hours.",
            priority='high',
            status='pending',
            due_date=timezone.now().date() + timedelta(days=1),
        )

        # Send Email notification to owner (muhammadazeemzahid1@gmail.com)
        send_lead_email_notification(lead, task)

        # Fire WhatsApp notification (mock if unconfigured)
        whatsapp_notifier.notify_new_lead(lead)

        # Dispatch outbound lead payload to n8n webhook
        send_n8n_webhook(lead)

        return JsonResponse(
            {
                'status': 'success',
                'message': 'Thank you! Your inquiry has been received. I will get back to you soon.',
                'lead_id': lead.pk,
            },
            status=201,
        )

    logger.warning('Lead form validation failed: %s', form.errors)
    return JsonResponse(
        {'status': 'error', 'message': 'Validation failed.', 'errors': form.errors},
        status=422,
    )


# ── Webhook Endpoint (CSRF exempt — token authenticated) ─────────────────────

@require_POST
@csrf_exempt
def webhook_new_lead(request):
    """
    POST /leads/webhook/new-lead/

    Accepts JSON payloads from external systems (e.g. Zapier, n8n, Make.com).
    Authenticates via a static bearer token stored in LEADS_WEBHOOK_SECRET.

    Headers required:
        Authorization: Bearer <LEADS_WEBHOOK_SECRET>
        Content-Type: application/json
    """
    # Token authentication — always enforced
    webhook_secret = os.environ.get('LEADS_WEBHOOK_SECRET', 'change-me-in-production').strip()
    auth_header = request.headers.get('Authorization', '')
    provided_token = auth_header.replace('Bearer ', '').strip()

    if provided_token != webhook_secret:
        logger.warning('Webhook called with invalid token.')
        return JsonResponse(
            {'status': 'error', 'message': 'Invalid or missing authorization token.'},
            status=401,
        )

    data, err = _parse_json(request)
    if err:
        return err

    form = LeadForm(data)
    if form.is_valid():
        lead = form.save(commit=False)
        lead.source = 'webhook'
        lead.save()
        logger.info('New lead via webhook: %s <%s>', lead.name, lead.email)

        # Auto-create initial follow-up task
        task = Task.objects.create(
            lead=lead,
            title=f"Follow up with webhook lead: {lead.name}",
            details=f"Inbound webhook lead received for {lead.get_service_type_display()}.",
            priority='high',
            status='pending',
            due_date=timezone.now().date() + timedelta(days=1),
        )

        # Send Email notification
        send_lead_email_notification(lead, task)

        # Send WhatsApp notification
        whatsapp_notifier.notify_new_lead(lead)

        return JsonResponse(
            {'status': 'success', 'message': 'Lead created.', 'lead_id': lead.pk},
            status=201,
        )


    logger.warning('Webhook lead validation failed: %s', form.errors)
    return JsonResponse(
        {'status': 'error', 'message': 'Validation failed.', 'errors': form.errors},
        status=422,
    )


# ── Lead CRUD API (admin-authenticated) ───────────────────────────────────────

@admin_required_json
@require_GET
def lead_list(request):
    """GET /leads/api/leads/ — Returns paginated list of all leads."""
    status_filter = request.GET.get('status', '')
    service_filter = request.GET.get('service_type', '')

    qs = Lead.objects.prefetch_related('tasks').all()
    if status_filter:
        qs = qs.filter(status=status_filter)
    if service_filter:
        qs = qs.filter(service_type=service_filter)

    leads = [_lead_to_dict(lead) for lead in qs]
    return JsonResponse({'status': 'success', 'count': len(leads), 'leads': leads})


@admin_required_json
def lead_detail(request, pk: int):
    """GET /leads/api/leads/<pk>/ — Returns a single lead by primary key."""
    if request.method != 'GET':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        lead = Lead.objects.prefetch_related('tasks').get(pk=pk)
    except Lead.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Lead {pk} not found.'}, status=404)

    return JsonResponse({'status': 'success', 'lead': _lead_to_dict(lead)})


@admin_required_json
def lead_update_status(request, pk: int):
    """
    PATCH /leads/api/leads/<pk>/status/

    Updates the status field of a lead and fires a WhatsApp notification.
    Expects JSON body: { "status": "<new_status>" }
    """
    if request.method != 'PATCH':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Lead {pk} not found.'}, status=404)

    data, err = _parse_json(request)
    if err:
        return err

    new_status = data.get('status', '').strip()
    valid_statuses = [s[0] for s in Lead.STATUS_CHOICES]
    if new_status not in valid_statuses:
        return JsonResponse(
            {
                'status': 'error',
                'message': f'Invalid status. Must be one of: {", ".join(valid_statuses)}.',
            },
            status=422,
        )

    old_status = lead.get_status_display()
    lead.status = new_status
    lead.save(update_fields=['status', 'updated_at'])
    logger.info('Lead %s status changed to %s.', lead.pk, new_status)

    # Notify on status change
    whatsapp_notifier.notify_status_change(lead, old_status)

    return JsonResponse({
        'status': 'success',
        'message': f'Lead status updated to {lead.get_status_display()}.',
        'lead': _lead_to_dict(lead),
    })


@admin_required_json
def lead_delete(request, pk: int):
    """DELETE /leads/api/leads/<pk>/delete/ — Permanently deletes a lead."""
    if request.method != 'DELETE':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        lead = Lead.objects.get(pk=pk)
    except Lead.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Lead {pk} not found.'}, status=404)

    name = str(lead)
    lead.delete()
    logger.info('Lead deleted: %s', name)
    return JsonResponse({'status': 'success', 'message': f'Lead "{name}" deleted.'})


# ── Task CRUD API (admin-authenticated) ───────────────────────────────────────

@admin_required_json
@require_POST
def task_create(request):
    """
    POST /leads/api/tasks/

    Creates a new Task linked to an existing Lead.
    Expects JSON body with task fields.
    """
    data, err = _parse_json(request)
    if err:
        return err

    form = TaskForm(data)
    if form.is_valid():
        task = form.save()
        logger.info('Task created: %s for lead %s', task.title, task.lead_id)
        return JsonResponse(
            {'status': 'success', 'message': 'Task created.', 'task': _task_to_dict(task)},
            status=201,
        )

    return JsonResponse(
        {'status': 'error', 'message': 'Validation failed.', 'errors': form.errors},
        status=422,
    )


@admin_required_json
def task_detail(request, pk: int):
    """GET /leads/api/tasks/<pk>/ — Returns a single task."""
    if request.method != 'GET':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        task = Task.objects.select_related('lead').get(pk=pk)
    except Task.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Task {pk} not found.'}, status=404)

    return JsonResponse({'status': 'success', 'task': _task_to_dict(task)})


@admin_required_json
def task_update(request, pk: int):
    """
    PATCH /leads/api/tasks/<pk>/update/

    Partially updates a Task. Send only the fields you want to change.
    """
    if request.method != 'PATCH':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Task {pk} not found.'}, status=404)

    data, err = _parse_json(request)
    if err:
        return err

    # Partial update: merge existing data with incoming changes
    existing = {
        'lead': task.lead_id,
        'title': task.title,
        'details': task.details,
        'priority': task.priority,
        'status': task.status,
        'due_date': task.due_date,
    }
    existing.update(data)

    form = TaskForm(existing, instance=task)
    if form.is_valid():
        task = form.save()
        logger.info('Task %s updated.', task.pk)
        return JsonResponse(
            {'status': 'success', 'message': 'Task updated.', 'task': _task_to_dict(task)},
        )

    return JsonResponse(
        {'status': 'error', 'message': 'Validation failed.', 'errors': form.errors},
        status=422,
    )


@admin_required_json
def task_delete(request, pk: int):
    """DELETE /leads/api/tasks/<pk>/delete/ — Permanently deletes a task."""
    if request.method != 'DELETE':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Task {pk} not found.'}, status=404)

    title = task.title
    task.delete()
    logger.info('Task deleted: %s', title)
    return JsonResponse({'status': 'success', 'message': f'Task "{title}" deleted.'})

