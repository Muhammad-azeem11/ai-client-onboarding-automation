"""
Full portfolio data upgrade script.
Run with: python manage.py shell < upgrade_portfolio.py
"""

from bio.models import Bio
from skills.models import Skill
from experience.models import Experience
from projects.models import Project
from datetime import date

# ─────────────────────────────────────────────
# 1. UPDATE BIO
# ─────────────────────────────────────────────
b = Bio.objects.first()
b.name    = "Muhammad Azeem Zahid"
b.title   = "Full-Stack Developer & Agentic AI Engineer"
b.email   = "muhammadazeemzahid1@gmail.com"
b.phone   = "+92 333 6541388"
b.location = "Lahore, Pakistan"
b.linkedin = "https://www.linkedin.com/in/muhammad-azeem-zahid-0936313b4/"
b.about   = (
    "Full-Stack Developer and Agentic AI Engineer with hands-on experience building "
    "intelligent automation systems, AI-powered workflows, and scalable web applications. "
    "Specialising in AI Agent development, LLM integration, Prompt Engineering, and "
    "Workflow Automation using modern frameworks and APIs. "
    "Passionate about combining Full-Stack engineering with cutting-edge Agentic AI to "
    "deliver real, measurable business impact."
)
b.address = "Lahore, Pakistan"
b.save()
print("✅  Bio updated.")

# ─────────────────────────────────────────────
# 2. UPDATE SKILLS (clean & re-seed)
# ─────────────────────────────────────────────
Skill.objects.all().delete()

skills = [
    # Core AI / Agentic
    ("Agentic AI",          "95"),
    ("AI Agents",           "93"),
    ("Prompt Engineering",  "95"),
    ("LLM Integration",     "92"),
    ("AI Automation",       "93"),
    ("Workflow Automation",  "92"),
    ("Ollama & Local LLMs", "90"),
    ("API Integration",     "95"),
    ("RAG (Retrieval-Augmented Generation)", "88"),
    ("MCP Basics",          "82"),
    # Full-Stack Web
    ("Python",              "92"),
    ("Django",              "90"),
    ("JavaScript",          "85"),
    ("HTML5 & CSS3",        "95"),
    ("REST APIs",           "90"),
    ("Git & GitHub",        "90"),
    # CS Fundamentals
    ("DSA & Algorithms",    "82"),
    ("SQL & Databases",     "83"),
    ("C++",                 "80"),
]

for name, level in skills:
    Skill.objects.create(name=name, level=level)

print(f"✅  {Skill.objects.count()} skills seeded.")

# ─────────────────────────────────────────────
# 3. UPDATE EXPERIENCE
# ─────────────────────────────────────────────
Experience.objects.all().delete()

Experience.objects.create(
    company     = "Wilsden Company",
    role        = "AI Automation & Agentic AI Engineer",
    start_date  = date(2026, 6, 1),
    end_date    = None,          # Present
    description = (
        "Designed and deployed end-to-end AI automation solutions for multiple real-world business workflows.\n"
        "• Built autonomous AI agents using LLMs, Ollama, and API integrations to replace repetitive manual processes.\n"
        "• Reduced human resource effort on 6+ core workflows by up to 70% through intelligent workflow automation.\n"
        "• Developed multi-step agentic pipelines with tool calling, document processing, and structured data extraction.\n"
        "• Integrated REST APIs, webhooks, and external services into unified AI-driven automation systems.\n"
        "• Collaborated directly with business stakeholders to map, analyse, and automate critical operational bottlenecks.\n"
        "• Improved team productivity and operational efficiency, delivering measurable cost savings across departments."
    ),
)

Experience.objects.create(
    company     = "DecodeLabs",
    role        = "Full-Stack Developer Intern",
    start_date  = date(2026, 5, 20),
    end_date    = date(2026, 6, 20),
    description = (
        "Developed responsive, production-ready web interfaces and contributed to full-stack Django projects.\n"
        "• Built dynamic web pages using HTML5, CSS3, JavaScript, and Django templating.\n"
        "• Integrated REST APIs and implemented CRUD operations with SQLite and Django ORM.\n"
        "• Delivered multiple client-facing project modules ahead of schedule during the internship programme."
    ),
)

print(f"✅  {Experience.objects.count()} experience entries updated.")

# ─────────────────────────────────────────────
# 4. REPLACE PROJECTS WITH ADVANCED AI WORK
# ─────────────────────────────────────────────
Project.objects.all().delete()

projects = [
    {
        "title": "AI Business Workflow Automation Suite",
        "tech_stack": "Python, LangChain, Ollama, REST APIs, Django, n8n",
        "description": (
            "Designed and deployed a comprehensive AI automation suite for Wilsden Company that automated 6+ "
            "critical business workflows end-to-end. The system uses autonomous AI agents with tool-calling "
            "capabilities to handle document processing, data extraction, email triage, and reporting — "
            "reducing manual effort by up to 70% and saving 40+ hours of human work per week."
        ),
        "link": "https://github.com/Muhammad-azeem11",
    },
    {
        "title": "Agentic AI Research & Document Intelligence System",
        "tech_stack": "Python, Ollama, LlamaIndex, RAG, FastAPI, ChromaDB",
        "description": (
            "Built a Retrieval-Augmented Generation (RAG) powered document intelligence agent capable of "
            "ingesting, indexing, and querying large document collections using local LLMs via Ollama. "
            "The agent autonomously answers complex queries, summarises reports, and extracts structured "
            "data — eliminating hours of manual document review per session."
        ),
        "link": "https://github.com/Muhammad-azeem11",
    },
    {
        "title": "Multi-Agent AI Orchestration Framework",
        "tech_stack": "Python, LangGraph, OpenAI API, Ollama, Tool Calling, REST APIs",
        "description": (
            "Engineered a multi-agent orchestration system where specialised AI sub-agents collaborate "
            "to complete complex, multi-step tasks autonomously. Agents handle research, data validation, "
            "API calls, and structured reporting with human-in-the-loop checkpoints. Designed for "
            "scalability, fault tolerance, and real-world enterprise deployment."
        ),
        "link": "https://github.com/Muhammad-azeem11",
    },
    {
        "title": "Full-Stack Django Portfolio with AI Showcase",
        "tech_stack": "Python, Django, Tailwind CSS, SQLite, Whitenoise, AI Integration",
        "description": (
            "Production-grade personal portfolio website built with Django and a modern glassmorphic UI. "
            "Features dynamic content management, smooth single-page scrolling, a dedicated AI & Agentic AI "
            "capabilities section, animated particle backgrounds, scrollspy navigation, and full mobile "
            "responsiveness. Deployed on PythonAnywhere with Whitenoise static file serving."
        ),
        "link": "https://github.com/Muhammad-azeem11/portfolio_project1",
    },
    {
        "title": "AI-Powered API Integration & Automation Pipeline",
        "tech_stack": "Python, REST APIs, Webhook Automation, Prompt Engineering, n8n, JSON",
        "description": (
            "Developed a modular AI-driven API integration pipeline connecting multiple external services "
            "through intelligent middleware. The system uses structured prompt engineering, function calling, "
            "and webhook triggers to automate data synchronisation, notification workflows, and cross-platform "
            "data transformation — reducing integration development time by 60%."
        ),
        "link": "https://github.com/Muhammad-azeem11",
    },
]

for p in projects:
    Project.objects.create(**p)

print(f"✅  {Project.objects.count()} projects seeded.")
print("\n🎉  All portfolio data upgraded successfully!")
