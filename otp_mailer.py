# otp_mailer.py
# Sends the forgot-password OTP by EMAIL to the admin's Gmail inbox
# (not to the individual user) - since this app only has a fixed,
# admin-managed set of accounts, the admin controls every reset.
#
# TO ACTUALLY SEND EMAIL (read this):
# Gmail requires an "App Password" to send mail via SMTP from code -
# your normal Gmail password will NOT work here.
#
#   1. Go to https://myaccount.google.com/security
#   2. Turn on 2-Step Verification (if not already on)
#   3. Go to https://myaccount.google.com/apppasswords
#   4. Create an App Password (choose "Mail" as the app)
#   5. Set these environment variables before running the app:
#        Windows (PowerShell):
#          $env:EMAIL_ADDRESS="your_gmail_address@gmail.com"
#          $env:EMAIL_APP_PASSWORD="the 16-character app password"
#        Mac/Linux:
#          export EMAIL_ADDRESS="your_gmail_address@gmail.com"
#          export EMAIL_APP_PASSWORD="the 16-character app password"
#   6. Restart the app.
#
# UNTIL you set those, the app runs in DEV MODE: the OTP is printed in
# this terminal instead of being emailed, so you can still test the
# flow for free.

import os
import smtplib
from email.mime.text import MIMEText

# Every OTP always goes to this inbox, regardless of which account
# requested the reset.
ADMIN_EMAIL = "salmanmasssalmanmasssalmanmass@gmail.com"

SENDER_EMAIL = os.environ.get("EMAIL_ADDRESS")
SENDER_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD")


def send_otp_email(otp, username):
    """Emails the OTP to ADMIN_EMAIL. Falls back to printing it in the
    terminal if no email credentials are configured."""

    subject = f"Student Registry - Password Reset OTP for '{username}'"
    body = (
        f"A password reset was requested for account: {username}\n\n"
        f"OTP: {otp}\n\n"
        f"This OTP expires in 5 minutes. If nobody requested this, you can ignore this email."
    )

    if not SENDER_EMAIL or not SENDER_APP_PASSWORD:
        print("=" * 50)
        print("[DEV MODE] No email credentials configured (EMAIL_ADDRESS / EMAIL_APP_PASSWORD).")
        print(f"[DEV MODE] OTP for account '{username}' is: {otp}")
        print(f"[DEV MODE] Would have emailed: {ADMIN_EMAIL}")
        print("=" * 50)
        return True

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = ADMIN_EMAIL

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, [ADMIN_EMAIL], msg.as_string())
        return True
    except Exception as exc:
        print(f"[EMAIL SEND FAILED] {exc}")
        print(f"[FALLBACK] OTP for account '{username}' is: {otp}")
        return False
