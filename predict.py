import smtplib
from email.message import EmailMessage

if result == "PHISHING":
    msg = EmailMessage()
    msg.set_content("Warning! Phishing URL detected.")
    msg["Subject"] = "Phishing Alert"
    msg["From"] = "your_email@gmail.com"
    msg["To"] = "receiver_email@gmail.com"

    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login("your_email@gmail.com", "your_app_password")
    server.send_message(msg)
    server.quit()