# otp_mailer.py
# Sends the forgot-password OTP by EMAIL to the admin's Gmail inbox
# (not to the individual user) - since this app only has a fixed,
# admin-managed set of accounts, the admin controls every reset.
#
# WHY THIS USES Brevo INSTEAD OF GMAIL SMTP:
# Render's free tier blocks outbound traffic on SMTP ports (25, 465, 587)
# as of Sept 2025 - see https://render.com/changelog/free-web-services-will-no-longer-allow-outbound-traffic-to-smtp-ports
# So directly connecting to smtp.gmail.com works locally but silently
# fails/hangs when deployed on Render's free plan.
#
# Brevo (formerly Sendinblue) sends email over a normal HTTPS API call
# (port 443), which Render does NOT block. Free plan gives 300 emails/day.
#
# SETUP (one-time):
#   1. Create a free account at https://www.brevo.com
#   2. Go to Senders, Domains & Dedicated IPs -> Senders -> add and verify
#      your Gmail address as a sender (Brevo emails you a verification link).
#   3. Go to Settings -> SMTP & API -> API Keys -> Generate a new API key.
#   4. Set these environment variables before running the app (locally)
#      and in your Render service's Environment settings (production):
#        Windows (PowerShell):
#          $env:BREVO_API_KEY="your_api_key_here"
#          $env:SENDER_EMAIL="your_verified_gmail@gmail.com"
#        Mac/Linux:
#          export BREVO_API_KEY="your_api_key_here"
#          export SENDER_EMAIL="your_verified_gmail@gmail.com"
#   5. Restart the app.
#
# UNTIL you set those, the app runs in DEV MODE: the OTP is printed in
# the terminal/logs instead of being emailed, so you can still test the
# flow for free (including on Render - check the Render "Logs" tab).

import os
import requests

# Every OTP always goes to this inbox, regardless of which account
# requested the reset.
ADMIN_EMAIL = "salmanmasssalmanmasssalmanmass@gmail.com"

BREVO_API_KEY = os.environ.get("BREVO_API_KEY")
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def send_otp_email(otp, username):
    """Emails the OTP to ADMIN_EMAIL via Brevo's HTTP API. Falls back to
    printing it in the terminal/logs if no API key is configured, or if
    the send fails for any reason."""

    subject = f"Student Registry - Password Reset OTP for '{username}'"
    html_body = (
        f"<p>A password reset was requested for account: <strong>{username}</strong></p>"
        f"<p style='font-size:22px;font-weight:bold;'>OTP: {otp}</p>"
        f"<p>This OTP expires in 5 minutes. If nobody requested this, you can ignore this email.</p>"
    )

    if not BREVO_API_KEY or not SENDER_EMAIL:
        print("=" * 50)
        print("[DEV MODE] No email credentials configured (BREVO_API_KEY / SENDER_EMAIL).")
        print(f"[DEV MODE] OTP for account '{username}' is: {otp}")
        print(f"[DEV MODE] Would have emailed: {ADMIN_EMAIL}")
        print("=" * 50)
        return True

    payload = {
        "sender": {"email": SENDER_EMAIL, "name": "Student Registry"},
        "to": [{"email": ADMIN_EMAIL}],
        "subject": subject,
        "htmlContent": html_body,
    }
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json",
    }

    try:
        response = requests.post(BREVO_API_URL, json=payload, headers=headers, timeout=10)
        if response.status_code >= 400:
            raise Exception(f"Brevo API error {response.status_code}: {response.text}")
        return True
    except Exception as exc:
        print(f"[EMAIL SEND FAILED] {exc}")
        print(f"[FALLBACK] OTP for account '{username}' is: {otp}")
        return False