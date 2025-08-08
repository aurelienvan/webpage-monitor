import smtplib
import ssl
import time
import hashlib
import requests
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# CONFIGURATION from environment variables
URL = os.getenv("URL_TO_MONITOR")
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
CHECK_INTERVAL = 60  # check every 60 seconds

def get_page_content(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print("Error fetching page:", e)
        return None

def hash_content(content):
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def send_email_notification():
    message = MIMEMultipart("alternative")
    message["Subject"] = "Page Content Changed!"
    message["From"] = EMAIL_SENDER
    message["To"] = EMAIL_RECEIVER

    text = f"The content of {URL} has changed."
    html = f"<html><body><p>The content of <a href='{URL}'>{URL}</a> has changed.</p></body></html>"

    message.attach(MIMEText(text, "plain"))
    message.attach(MIMEText(html, "html"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, message.as_string())

def monitor():
    print("Monitoring started...")
    last_hash = None
    while True:
        content = get_page_content(URL)
        if content:
            current_hash = hash_content(content)
            if last_hash and current_hash != last_hash:
                print("Change detected! Sending email.")
                send_email_notification()
            else:
                print("No change.")
            last_hash = current_hash
        else:
            print("Failed to fetch content.")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    monitor()
