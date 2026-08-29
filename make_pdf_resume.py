import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

def generate_pdf():
    pdf_path = r"C:\Users\ibrahim laptops\Desktop\azeem updated resume.pdf"
    
    # Page setup - 0.4 inch margins to guarantee exact single-page fit
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=28,
        rightMargin=28,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()

    # Custom styles
    name_style = ParagraphStyle(
        'NameStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0F172A')
    )

    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0284C7')
    )

    contact_style = ParagraphStyle(
        'ContactStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#475569')
    )

    sec_heading_style = ParagraphStyle(
        'SecHeadingStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=12,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=2
    )

    summary_style = ParagraphStyle(
        'SummaryStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor('#334155')
    )

    item_title_style = ParagraphStyle(
        'ItemTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#0F172A')
    )

    item_sub_style = ParagraphStyle(
        'ItemSub',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#475569')
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.2,
        leading=10.8,
        textColor=colors.HexColor('#334155'),
        leftIndent=10,
        firstLineIndent=-6,
        spaceAfter=1.5
    )

    story = []

    # 1. HEADER
    story.append(Paragraph("MUHAMMAD AZEEM ZAHID", name_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Full-Stack Developer &amp; Agentic AI Engineer", title_style))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "Lahore, Pakistan &nbsp;|&nbsp; +92 333 6541388 &nbsp;|&nbsp; "
        "<a href='mailto:muhammadazeemzahid1@gmail.com' color='#0284C7'>muhammadazeemzahid1@gmail.com</a> &nbsp;|&nbsp; "
        "<a href='https://www.linkedin.com/in/muhammad-azeem-zahid-0936313b4/' color='#0284C7'>LinkedIn Profile</a> &nbsp;|&nbsp; "
        "<a href='https://github.com/Muhammad-azeem11' color='#0284C7'>GitHub Profile</a>",
        contact_style
    ))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#0284C7'), spaceAfter=5, spaceBefore=0))

    # 2. PROFESSIONAL SUMMARY
    story.append(Paragraph("PROFESSIONAL SUMMARY", sec_heading_style))
    story.append(Paragraph(
        "Results-driven <b>Full-Stack Developer &amp; Agentic AI Engineer</b> with hands-on expertise building scalable web applications, autonomous AI agents, and enterprise workflow automation systems. Proven track record at Wilsden Company automating 6+ core business workflows, reducing manual effort by up to 70% using LLMs, Ollama, LangChain, and API integrations. Skilled in Python, Django, JavaScript, Prompt Engineering, RAG architectures, and RESTful API development.",
        summary_style
    ))
    story.append(Spacer(1, 5))

    # 3. TECHNICAL SKILLS
    story.append(Paragraph("TECHNICAL SKILLS", sec_heading_style))
    skills_text = (
        "<b>AI &amp; Agentic Systems:</b> Agentic AI, Autonomous AI Agents, Prompt Engineering, LLM Integration (OpenAI, Claude, Ollama), RAG Architectures, Multi-Agent Orchestration, MCP Basics.<br/>"
        "<b>Full-Stack &amp; Web:</b> Python, Django, JavaScript (ES6+), HTML5, CSS3, Tailwind CSS, RESTful APIs, Webhooks, JSON.<br/>"
        "<b>Automation &amp; Tools:</b> Workflow Automation, n8n, Git, GitHub, SQLite, Postman, Linux CLI.<br/>"
        "<b>Core Computer Science:</b> Data Structures &amp; Algorithms (DSA), Object-Oriented Programming (OOP), C++, Database Design."
    )
    story.append(Paragraph(skills_text, summary_style))
    story.append(Spacer(1, 5))

    # 4. PROFESSIONAL EXPERIENCE
    story.append(Paragraph("PROFESSIONAL EXPERIENCE", sec_heading_style))
    
    # Wilsden Company
    story.append(Paragraph("<b>AI Automation &amp; Agentic AI Engineer</b> &nbsp;|&nbsp; Wilsden Company <font color='#64748B' size=8><i>(June 2026 – Present | Lahore, Pakistan)</i></font>", item_title_style))
    story.append(Paragraph("&bull; Architected and deployed end-to-end AI automation solutions for 6+ enterprise workflows, reducing manual effort by 70% and saving 40+ human hours per week.", bullet_style))
    story.append(Paragraph("&bull; Built multi-step autonomous AI agents utilizing LLMs, local Ollama models, and custom tool-calling mechanisms for document extraction, email triage, and reporting.", bullet_style))
    story.append(Paragraph("&bull; Integrated REST APIs, webhooks, and middleware to orchestrate automated data pipelines across cross-departmental systems.", bullet_style))
    story.append(Paragraph("&bull; Partnered directly with business stakeholders to audit operational bottlenecks and deliver scalable, AI-driven automation tools.", bullet_style))
    story.append(Spacer(1, 3))

    # DecodeLabs
    story.append(Paragraph("<b>Full-Stack Developer Intern</b> &nbsp;|&nbsp; DecodeLabs <font color='#64748B' size=8><i>(May 2026 – June 2026 | Lahore, Pakistan)</i></font>", item_title_style))
    story.append(Paragraph("&bull; Developed responsive, production-ready web interfaces utilizing HTML5, CSS3, JavaScript, and Django template inheritance.", bullet_style))
    story.append(Paragraph("&bull; Built REST API integration endpoints and implemented database CRUD operations using Django ORM and SQLite.", bullet_style))
    story.append(Paragraph("&bull; Collaborated within an agile team to deliver client-facing web modules 15% ahead of project deadlines.", bullet_style))
    story.append(Spacer(1, 5))

    # 5. FEATURED PROJECTS
    story.append(Paragraph("FEATURED PROJECTS", sec_heading_style))
    
    story.append(Paragraph("<b>AI Business Workflow Automation Suite</b> <font color='#0284C7'>| Python, LangChain, Ollama, Django, REST APIs, n8n</font>", item_title_style))
    story.append(Paragraph("&bull; Engineered an enterprise automation suite using autonomous agents with tool-calling capabilities to handle automated document parsing, data validation, and email triage (70% time reduction).", bullet_style))

    story.append(Paragraph("<b>Agentic AI Research &amp; Document Intelligence System</b> <font color='#0284C7'>| Python, Ollama, LlamaIndex, RAG, FastAPI, ChromaDB</font>", item_title_style))
    story.append(Paragraph("&bull; Developed a local RAG system running open-source models via Ollama for offline document Q&amp;A, automated summarization, and high-precision structured data extraction.", bullet_style))

    story.append(Paragraph("<b>Multi-Agent AI Orchestration Framework</b> <font color='#0284C7'>| Python, LangGraph, OpenAI API, Ollama, Tool Calling, REST APIs</font>", item_title_style))
    story.append(Paragraph("&bull; Designed a multi-agent orchestration framework where specialized sub-agents execute multi-step workflows with human-in-the-loop validation checkpoints.", bullet_style))

    story.append(Paragraph("<b>Full-Stack Django Portfolio with AI Showcase</b> <font color='#0284C7'>| Python, Django, Tailwind CSS, SQLite, Whitenoise</font>", item_title_style))
    story.append(Paragraph("&bull; Built a high-performance, glassmorphic single-page portfolio featuring dynamic context rendering, live scrollspy navigation, and production deployment.", bullet_style))
    story.append(Spacer(1, 5))

    # 6. EDUCATION
    story.append(Paragraph("EDUCATION", sec_heading_style))
    story.append(Paragraph("<b>Bachelor of Science in Computer Science (BSCS)</b> &nbsp;|&nbsp; University of Management and Technology (UMT), Lahore <font color='#64748B' size=8><i>(2023 – Present)</i></font>", summary_style))
    story.append(Paragraph("<b>Intermediate in Computer Science (ICS)</b> &nbsp;|&nbsp; Punjab Group of Colleges, Lahore <font color='#64748B' size=8><i>(2021 – 2023)</i></font>", summary_style))
    story.append(Spacer(1, 5))

    # 7. LANGUAGES
    story.append(Paragraph("LANGUAGES", sec_heading_style))
    story.append(Paragraph("<b>English:</b> Professional Working Proficiency &nbsp;|&nbsp; <b>Urdu:</b> Native / Full Professional Proficiency", summary_style))

    # Build PDF
    doc.build(story)
    print("PDF generated successfully at:", pdf_path)

if __name__ == '__main__':
    generate_pdf()
