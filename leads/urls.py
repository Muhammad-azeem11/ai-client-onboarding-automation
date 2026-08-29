"""
URL routing for the Client Lead Management System.

Prefix: /leads/ (configured in portfolio/urls.py)

Endpoints:
    Public (CSRF-protected form POST):
        POST  /leads/submit/                   → submit_lead

    External Webhook (CSRF-exempt, token-authenticated):
        POST  /leads/webhook/new-lead/          → webhook_new_lead

    Admin-only JSON API (session-authenticated):
        GET   /leads/api/leads/                → lead_list
        GET   /leads/api/leads/<pk>/           → lead_detail
        PATCH /leads/api/leads/<pk>/status/    → lead_update_status
        DELETE/leads/api/leads/<pk>/delete/    → lead_delete
        POST  /leads/api/tasks/                → task_create
        GET   /leads/api/tasks/<pk>/           → task_detail
        PATCH /leads/api/tasks/<pk>/update/    → task_update
        DELETE/leads/api/tasks/<pk>/delete/    → task_delete
"""

from django.urls import path

from . import views

app_name = 'leads'

urlpatterns = [
    # ── Public: Inquiry page (HTML) ───────────────────────────────────────────────
    path('', views.inquiry_page, name='inquiry'),

    # ── Public: Portfolio contact form ─────────────────────────────────────
    path('submit/', views.submit_lead, name='submit_lead'),

    # ── Public: External webhook ───────────────────────────────────────────
    path('webhook/new-lead/', views.webhook_new_lead, name='webhook_new_lead'),

    # ── Admin API: Leads ───────────────────────────────────────────────────
    path('api/leads/', views.lead_list, name='lead_list'),
    path('api/leads/<int:pk>/', views.lead_detail, name='lead_detail'),
    path('api/leads/<int:pk>/status/', views.lead_update_status, name='lead_update_status'),
    path('api/leads/<int:pk>/delete/', views.lead_delete, name='lead_delete'),

    # ── Admin API: Tasks ───────────────────────────────────────────────────
    path('api/tasks/', views.task_create, name='task_create'),
    path('api/tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('api/tasks/<int:pk>/update/', views.task_update, name='task_update'),
    path('api/tasks/<int:pk>/delete/', views.task_delete, name='task_delete'),
]
