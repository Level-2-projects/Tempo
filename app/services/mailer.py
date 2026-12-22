"""Sending email over SMTP. Settings come from environment variables, never from the code.

TEMPO_SMTP_HOST       e.g. smtp.gmail.com
TEMPO_SMTP_PORT       default 587
TEMPO_SMTP_USER       the mailbox login
TEMPO_SMTP_PASSWORD   for Gmail this is an App Password, not the account password
TEMPO_SMTP_FROM       default: the user
TEMPO_SMTP_SECURITY   starttls (default), ssl or none
TEMPO_MAIL_LANG       ar (default) or en: the language of the emails
"""

import html
import os
import smtplib
import ssl
from email.message import EmailMessage


def settings():
    user = os.environ.get("TEMPO_SMTP_USER", "")
    return {
        "host": os.environ.get("TEMPO_SMTP_HOST", ""),
        "port": int(os.environ.get("TEMPO_SMTP_PORT", "587") or 587),
        "user": user,
        "password": os.environ.get("TEMPO_SMTP_PASSWORD", ""),
        "from": os.environ.get("TEMPO_SMTP_FROM", "") or user,
        "security": os.environ.get("TEMPO_SMTP_SECURITY", "starttls").lower(),
    }


def configured():
    s = settings()
    return bool(s["host"] and s["from"])


def mail_lang():
    return "en" if os.environ.get("TEMPO_MAIL_LANG", "ar").lower().startswith("en") else "ar"


_STATIC = os.path.join(os.path.dirname(__file__), "..", "static")


def _find_logo():
    """The logo ships as logo.png or logo.jpg depending on the build; accept either."""
    for name in ("logo.png", "logo.jpg", "logo.jpeg"):
        path = os.path.join(_STATIC, name)
        if os.path.exists(path):
            return path, ("png" if name.endswith("png") else "jpeg")
    return None, "png"


LOGO, LOGO_SUBTYPE = _find_logo()


def to_html(subject, body):
    """A branded card: logo header, section titles, label/value rows. Right-to-left for Arabic."""
    rtl = any("\u0600" <= ch <= "\u06ff" for ch in subject + body)
    side, direction = ("right", "rtl") if rtl else ("left", "ltr")
    base = f"direction:{direction};text-align:{side};margin:0;"
    parts = []
    for line in (x.strip() for x in body.splitlines()):
        if not line:
            continue
        text = html.escape(line)
        label, sep, value = line.partition(": ")
        if line.endswith(":"):
            parts.append(
                f'<h3 dir="{direction}" style="{base}color:#0f766e;font-size:16px;padding:16px 0 6px">{text[:-1]}</h3>'
            )
        elif line.startswith(("-", "\u2022", "*")):
            bullet = html.escape(line.lstrip("-\u2022* "))
            parts.append(
                f'<p dir="{direction}" style="{base}background:#f0fdfa;border-radius:8px;padding:8px 12px;margin-bottom:6px">{bullet}</p>'
            )
        elif sep and len(label) < 30 and "|" not in line:
            parts.append(
                f'<p dir="{direction}" style="{base}padding:8px 0;border-bottom:1px solid #e5e7eb"><b style="color:#64748b">{html.escape(label)}:</b> {html.escape(value)}</p>'
            )
        else:
            parts.append(f'<p dir="{direction}" style="{base}padding:6px 0">{text}</p>')
    title = html.escape(subject.replace("[Tempo]", "").strip())
    return (
        f'<html dir="{direction}" lang="{"ar" if rtl else "en"}"><body dir="{direction}" style="margin:0;background:#f1f5f9;font-family:Tahoma,Arial,sans-serif;color:#111827">'
        f'<div style="max-width:600px;margin:0 auto;padding:20px">'
        f'<div style="background:#0b1512;border-radius:14px 14px 0 0;padding:18px;text-align:center">'
        f'<img src="cid:logo" width="48" height="48" alt="Tempo"><div style="color:#5eead4;font-size:22px;font-weight:bold">Tempo</div></div>'
        f'<div dir="{direction}" style="background:#ffffff;border-radius:0 0 14px 14px;padding:22px;font-size:15px;line-height:1.8">'
        f'<h2 dir="{direction}" style="{base}font-size:19px;padding-bottom:10px">{title}</h2>{"".join(parts)}</div></div></body></html>'
    )


def build(sender, to, subject, body):
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, to, subject
    msg.set_content(body)
    msg.add_alternative(to_html(subject, body), subtype="html")
    if LOGO:
        with open(LOGO, "rb") as f:
            msg.get_payload()[1].add_related(f.read(), "image", LOGO_SUBTYPE, cid="<logo>")
    return msg


def smtp_send(to, subject, body):
    """Send one branded email (with a plain-text copy). Raises on any failure so the caller can log it."""
    s = settings()
    msg = build(s["from"], to, subject, body)
    if s["security"] == "ssl":
        server = smtplib.SMTP_SSL(s["host"], s["port"], timeout=15, context=ssl.create_default_context())
    else:
        server = smtplib.SMTP(s["host"], s["port"], timeout=15)
    with server:
        if s["security"] == "starttls":
            server.starttls(context=ssl.create_default_context())
        if s["user"]:
            server.login(s["user"], s["password"])
        server.send_message(msg)
