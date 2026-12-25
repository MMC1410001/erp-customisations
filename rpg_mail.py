import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List

load_dotenv()

app = FastAPI(
    title="Email Sending Service",
    description="A secure microservice to send emails via Gmail SMTP."
)

origins = [
    "https://acmevoice-acmeerp.m.erpnext.com/",
    "https://api.example.com"
    # "http://your-local-frappe-site.localhost" # Example for local development
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Model ---
class EmailSchema(BaseModel):
    recipients: List[EmailStr]
    subject: str
    html_content: str

# --- Helper function to send email via Gmail SMTP ---
def send_gmail(recipients: List[str], subject: str, html_content: str):
    """Send email using Gmail SMTP to multiple recipients"""
    
    gmail_user = os.environ.get('GMAIL_USER')
    gmail_app_password = os.environ.get('GMAIL_APP_PASSWORD')
    
    if not gmail_user or not gmail_app_password:
        raise ValueError("Gmail credentials not configured")
    
    # Create message
    message = MIMEMultipart('alternative')
    message['From'] = gmail_user
    message['To'] = ', '.join(recipients)  # Join multiple recipients
    message['Subject'] = subject
    
    # Attach HTML content
    html_part = MIMEText(html_content, 'html')
    message.attach(html_part)
    
    # Connect to Gmail SMTP server
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    
    # Login
    server.login(gmail_user, gmail_app_password)
    
    # Send email to all recipients
    server.sendmail(gmail_user, recipients, message.as_string())
    server.quit()

# --- API Endpoint ---
@app.post("/send-email")
async def send_email(email_data: EmailSchema):
    gmail_user = os.environ.get("GMAIL_USER")
    gmail_app_password = os.environ.get("GMAIL_APP_PASSWORD")
    
    if not gmail_user or not gmail_app_password:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gmail SMTP configuration is missing on the server.",
        )
    
    try:
        send_gmail(
            recipients=email_data.recipients,
            subject=email_data.subject,
            html_content=email_data.html_content
        )
        return {
            "status": "success",
            "message": f"Email sent successfully to {len(email_data.recipients)} recipient(s)."
        }
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Gmail authentication failed. Check your credentials and app password.",
        )
    except smtplib.SMTPException as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SMTP error occurred: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )

@app.get("/")
def read_root():
    return {"status": "Email service is running (Gmail SMTP)"}