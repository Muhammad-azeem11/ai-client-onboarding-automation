"""
Data models for the Client Lead Management System.

Models:
    Lead  - Captures client inquiries submitted through the portfolio.
    Task  - Follow-up action items attached to a Lead.
"""
from django.db import models
from django.utils import timezone


class Lead(models.Model):
    """
    Represents a prospective client or project inquiry captured
    from the portfolio contact form or the webhook endpoint.
    """

    # ── Service type choices ─────────────────────────────────────────────────
    SERVICE_CHOICES = [
        ('full_stack', 'Full-Stack Web Development'),
        ('agentic_ai', 'Agentic AI / LLM Integration'),
        ('automation', 'Workflow Automation'),
        ('api', 'API Development & Integration'),
        ('consulting', 'Consulting / Code Review'),
        ('other', 'Other'),
    ]

    # ── Budget range choices ─────────────────────────────────────────────────
    BUDGET_CHOICES = [
        ('under_1k', 'Under $1,000'),
        ('1k_5k', '$1,000 – $5,000'),
        ('5k_10k', '$5,000 – $10,000'),
        ('10k_plus', '$10,000+'),
        ('undisclosed', 'Prefer not to say'),
    ]

    # ── Lead status choices ──────────────────────────────────────────────────
    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('in_progress', 'In Progress'),
        ('converted', 'Converted'),
        ('archived', 'Archived'),
    ]

    # ── Source choices ───────────────────────────────────────────────────────
    SOURCE_CHOICES = [
        ('portfolio_form', 'Portfolio Contact Form'),
        ('webhook', 'Webhook (External)'),
        ('manual', 'Manual Entry'),
    ]

    # ── Core contact fields ──────────────────────────────────────────────────
    name = models.CharField(max_length=150, help_text='Full name of the lead / client.')
    email = models.EmailField(help_text='Primary contact email.')
    phone = models.CharField(
        max_length=30,
        blank=True,
        default='',
        help_text='Optional phone / WhatsApp number including country code.',
    )
    company = models.CharField(
        max_length=150,
        blank=True,
        default='',
        help_text='Optional company or organization name.',
    )
    deadline = models.DateField(
        null=True,
        blank=True,
        help_text='Optional project deadline.',
    )

    # ── Inquiry fields ───────────────────────────────────────────────────────
    service_type = models.CharField(
        max_length=30,
        choices=SERVICE_CHOICES,
        default='other',
        help_text='Type of service the lead is interested in.',
    )
    budget_range = models.CharField(
        max_length=20,
        choices=BUDGET_CHOICES,
        blank=True,
        default='undisclosed',
        help_text='Approximate project budget range.',
    )
    message = models.TextField(help_text='Detailed inquiry / project description from the lead.')

    # ── CRM tracking fields ──────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        db_index=True,
        help_text='Current stage of this lead in the pipeline.',
    )
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default='portfolio_form',
        help_text='How this lead was captured.',
    )
    notes = models.TextField(
        blank=True,
        default='',
        help_text='Internal notes (not visible to the lead).',
    )

    # ── Timestamps ───────────────────────────────────────────────────────────
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Lead'
        verbose_name_plural = 'Leads'

    def __str__(self):
        return f'{self.name} <{self.email}> [{self.get_status_display()}]'

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('leads:lead_detail', kwargs={'pk': self.pk})


class Task(models.Model):
    """
    A follow-up action item linked to a Lead.
    Enables basic CRM task tracking directly in the admin.
    """

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    TASK_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ]

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text='The lead this task is associated with.',
    )
    title = models.CharField(max_length=200, help_text='Short description of the task.')
    details = models.TextField(
        blank=True,
        default='',
        help_text='Additional context or notes for this task.',
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium',
    )
    status = models.CharField(
        max_length=20,
        choices=TASK_STATUS_CHOICES,
        default='pending',
        db_index=True,
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        help_text='Optional deadline for this task.',
    )

    # ── Timestamps ───────────────────────────────────────────────────────────
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['due_date', '-priority']
        verbose_name = 'Task'
        verbose_name_plural = 'Tasks'

    def __str__(self):
        return f'[{self.get_priority_display()}] {self.title} → {self.lead.name}'
