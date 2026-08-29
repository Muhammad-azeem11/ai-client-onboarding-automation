# AI Client Onboarding & Operations Automation

AI-powered client onboarding system that automates lead intake, qualification, task creation, and operational workflows using n8n and Django.

## Overview

This project solves the operational bottlenecks of manual client onboarding by orchestrating a fully autonomous workflow. When a prospective client submits an intake form, the system automatically captures the data, triggers a multi-step n8n automation pipeline via webhooks, qualifies the lead, and delegates operational tasks to the appropriate backend systems.

## Key Features

- **Automated Lead Intake:** Secure Django backend capturing form submissions and routing them to automation pipelines.
- **Webhook Orchestration:** Real-time data transfer to n8n workflows for immediate processing.
- **Data Synchronization:** Syncs incoming lead information with operational databases automatically.
- **Asynchronous Processing:** Non-blocking webhook triggers ensuring high performance during high-traffic intake periods.

## System Architecture

```text
User/Client → Django Web UI → REST API / Webhooks → n8n Automation Pipeline → Database & Email Notifications
```

## Tech Stack

- **Backend:** Python, Django
- **Automation:** n8n, Webhooks
- **Database:** SQLite (Development) / PostgreSQL (Production)
- **APIs:** REST APIs, custom webhook endpoints

## Business Use Case

This architecture is designed for agencies, professional service firms, and SaaS companies that require immediate, error-free processing of new clients. By replacing manual data entry with n8n workflow automation, businesses can reduce onboarding time from days to seconds while eliminating administrative overhead.

## Project Structure

- `/core` - Application logic and automation trigger functions
- `/leads` - Data models for client management and qualification
- `/n8n_workflows` - Example JSON exports of n8n automation pipelines
- `activate_n8n_workflow.py` - Script handling dynamic webhook activation

## Setup & Local Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Muhammad-azeem11/ai-client-onboarding-automation.git
   cd ai-client-onboarding-automation
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations and start the server:**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Environment Variables

For security, API keys and webhook URLs are not hardcoded. Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

## Security

This repository follows strict security practices. All SQLite databases (`.sqlite`, `.sqlite3`) containing test or client data have been added to `.gitignore`. Authentication credentials and webhook endpoints must be managed entirely through local environment variables.

---

> **Note:** This repository demonstrates the Django integration and webhook orchestration layer. n8n workflows are executed securely on a separate automation instance.
