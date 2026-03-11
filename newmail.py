import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def read_credentials():
    with open("info.txt", "r") as f:
        lines = [line.strip() for line in f.readlines()]

    if len(lines) < 4:
        raise ValueError("info.txt is incomplete. Please log in again.")

    return {
        "email":     lines[0],
        "password":  lines[1],
        "smtp":      lines[2],
        "smtp_port": int(lines[3]),
        "imap":      lines[4] if len(lines) > 4 else "",
        "provider":  lines[5] if len(lines) > 5 else "",
    }


def send_email(to: str, cc: str, bcc: str, subject: str, body: str) -> None:

    creds = read_credentials()

    msg = MIMEMultipart()
    msg["From"] = creds["email"]
    msg["To"] = to
    if cc:
        msg["Cc"] = cc
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    recipients = [addr.strip() for addr in to.split(",") if addr.strip()]
    if cc:
        recipients += [addr.strip() for addr in cc.split(",") if addr.strip()]
    if bcc:
        recipients += [addr.strip() for addr in bcc.split(",") if addr.strip()]

    with smtplib.SMTP(creds["smtp"], creds["smtp_port"]) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(creds["email"], creds["password"])
        server.sendmail(creds["email"], recipients, msg.as_string())
