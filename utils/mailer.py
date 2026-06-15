import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from icecream import ic

def send_otp_email(to_email: str, otp: str):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not smtp_user or not smtp_password:
        ic("SMTP credentials not found. Check your .env file.")
        ic(f"Mocking email send. OTP for {to_email} is {otp}")
        return True # Mock send for development

    msg = MIMEMultipart()
    msg['From'] = smtp_user
    msg['To'] = to_email
    msg['Subject'] = "Your Sling Bag Login OTP"

    body = f"""
    Hello,
    
    Your OTP for logging into Sling Bag is: {otp}
    
    This OTP is valid for 5 minutes. If you did not request this, please ignore this email.
    
    Regards,
    Sling Bag Team
    """
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_password)
        text = msg.as_string()
        server.sendmail(smtp_user, to_email, text)
        server.quit()
        ic(f"OTP sent to {to_email} successfully.")
        return True
    except Exception as e:
        ic(f"Failed to send email: {e}")
        return False
