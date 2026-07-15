# Student Registry

A Flask-based student registry web app with:
- Fixed, admin-managed logins (10 default accounts, no public sign-up)
- OTP-based password reset — OTP is emailed to the admin's Gmail inbox
- Per-user student records (each user only sees their own data)
- Add / edit / delete students with strict input validation
- Responsive, styled UI

## Local Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

Default accounts (edit `DEFAULT_USERS` in `database.py` to change these
before first run): `user1` ... `user10`, password `Student@123` for all.

## Environment Variables

| Variable            | Required | Purpose                                              |
|----------------------|----------|-------------------------------------------------------|
| `SECRET_KEY`         | Recommended for production | Flask session signing key |
| `EMAIL_ADDRESS`      | Optional | Gmail address used to send OTP emails. Without it, OTPs print to the server console/logs instead (dev mode). |
| `EMAIL_APP_PASSWORD` | Optional | Gmail App Password (not your regular password) for the above address |
| `PORT`               | Set automatically by Render | Port the app listens on |

## Deployment (Render)

This repo includes a `Procfile` and `requirements.txt`, so it deploys on
Render as a standard Python web service. See the deployment guide for
exact steps.

**Note on the database:** this project uses SQLite (`students.db`), which
is stored on local disk. Render's free-tier filesystem is ephemeral —
the database resets on every redeploy/restart. Fine for a demo/project,
but for persistent production data, switch to a hosted database
(e.g. Render's managed PostgreSQL) or a Render persistent disk.
