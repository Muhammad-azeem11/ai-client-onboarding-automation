import os
import django
from django.core.mail import send_mail

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')
django.setup()

try:
    send_mail(
        subject="Test Email from Django",
        message="This is a test email to verify that the SMTP App Password is working correctly.",
        from_email=None,  # Uses DEFAULT_FROM_EMAIL
        recipient_list=["muhammadazeemzahid1@gmail.com"],
        fail_silently=False,
    )
    print("Email sent successfully! The App Password is correct.")
except Exception as e:
    print(f"Failed to send email: {e}")
