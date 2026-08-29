"""
Django Admin configuration for the Client Lead Management System.

Features:
    - Rich list views with status colour coding
    - Sidebar filters for pipeline management
    - Full-text search across contact fields
    - Inline Task management on the Lead detail page
    - Bulk status-change admin actions
"""
from django.contrib import admin
from django.utils.html import format_html

from .models import Lead, Task


# ── Inline ────────────────────────────────────────────────────────────────────

class TaskInline(admin.TabularInline):
    """Render Tasks as an inline table on the Lead detail page."""
    model = Task
    extra = 1
    fields = ('title', 'priority', 'status', 'due_date', 'details')
    ordering = ('due_date',)


# ── Lead Admin ────────────────────────────────────────────────────────────────

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    # List view configuration
    list_display = (
        'name', 'email', 'phone_display', 'service_type_display',
        'budget_range', 'status_badge', 'source', 'created_at',
    )
    list_display_links = ('name', 'email')
    list_filter = ('status', 'service_type', 'budget_range', 'source', 'created_at')
    search_fields = ('name', 'email', 'phone', 'message', 'notes')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 25

    # Detail page configuration
    readonly_fields = ('created_at', 'updated_at', 'source')
    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email', 'phone', 'company'),
        }),
        ('Inquiry Details', {
            'fields': ('service_type', 'budget_range', 'deadline', 'message'),
        }),
        ('Lead Management', {
            'fields': ('status', 'source', 'notes'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    inlines = [TaskInline]

    # ── Computed display columns ──────────────────────────────────────────────

    @admin.display(description='Phone / WhatsApp')
    def phone_display(self, obj):
        if obj.phone:
            clean = obj.phone.replace(' ', '').replace('+', '')
            return format_html(
                '<a href="https://wa.me/{}" target="_blank">{}</a>',
                clean, obj.phone,
            )
        return '—'

    @admin.display(description='Service')
    def service_type_display(self, obj):
        return obj.get_service_type_display()

    @admin.display(description='Status')
    def status_badge(self, obj):
        colours = {
            'new': '#3b82f6',         # blue
            'contacted': '#f59e0b',   # amber
            'in_progress': '#8b5cf6', # purple
            'converted': '#10b981',   # green
            'archived': '#6b7280',    # grey
        }
        colour = colours.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:4px;font-size:11px">{}</span>',
            colour, obj.get_status_display(),
        )

    # ── Bulk actions ─────────────────────────────────────────────────────────

    @admin.action(description='Mark selected leads as Contacted')
    def mark_contacted(self, request, queryset):
        updated = queryset.update(status='contacted')
        self.message_user(request, f'{updated} lead(s) marked as Contacted.')

    @admin.action(description='Mark selected leads as Converted')
    def mark_converted(self, request, queryset):
        updated = queryset.update(status='converted')
        self.message_user(request, f'{updated} lead(s) marked as Converted.')

    @admin.action(description='Archive selected leads')
    def archive_leads(self, request, queryset):
        updated = queryset.update(status='archived')
        self.message_user(request, f'{updated} lead(s) archived.')

    actions = [mark_contacted, mark_converted, archive_leads]


# ── Task Admin ────────────────────────────────────────────────────────────────

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'lead', 'priority', 'status', 'due_date', 'created_at')
    list_filter = ('status', 'priority', 'due_date')
    search_fields = ('title', 'details', 'lead__name', 'lead__email')
    ordering = ('due_date',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 25
