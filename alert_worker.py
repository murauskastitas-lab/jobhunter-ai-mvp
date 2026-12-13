"""Four-hour personal job scanner with SMTP email digests.

Required Railway variables:
ENABLE_JOB_ALERTS=true
JOB_ALERT_EMAIL=destination@example.com
SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
Optional: EMAIL_FROM, SMTP_USE_SSL, ALERT_SCAN_INTERVAL_HOURS
"""
import logging
import os
import smtplib
import sqlite3
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from apscheduler.schedulers.background import BackgroundScheduler

from app import app, db, discover_jobs, _deterministic_score

log = logging.getLogger("jobhunter.alerts")
_scheduler = None


def _email_settings():
    required = ("JOB_ALERT_EMAIL", "SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing email alert settings: " + ", ".join(missing))
    return {
        "to": os.environ["JOB_ALERT_EMAIL"].strip(),
        "host": os.environ["SMTP_HOST"].strip(),
        "port": int(os.getenv("SMTP_PORT", "587")),
        "user": os.environ["SMTP_USER"],
        "password": os.environ["SMTP_PASSWORD"],
        "from": os.getenv("EMAIL_FROM", os.environ["SMTP_USER"]).strip(),
        "ssl": os.getenv("SMTP_USE_SSL", "false").lower() in ("1", "true", "yes"),
    }


def _send_email(subject, body, settings):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings["from"]
    message["To"] = settings["to"]
    message.set_content(body)
    if settings["ssl"]:
        with smtplib.SMTP_SSL(settings["host"], settings["port"], timeout=30) as smtp:
            smtp.login(settings["user"], settings["password"])
            smtp.send_message(message)
    else:
        with smtplib.SMTP(settings["host"], settings["port"], timeout=30) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()
            smtp.login(settings["user"], settings["password"])
            smtp.send_message(message)


def _ensure_alert_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerted_jobs (
            profile_id TEXT NOT NULL,
            job_url TEXT NOT NULL,
            title TEXT,
            company TEXT,
            alerted_at TEXT NOT NULL,
            PRIMARY KEY (profile_id, job_url)
        )
    """)
    conn.commit()


def scan_and_email():
    """Scan NL, DK and explicitly worldwide remote listings; email only new matches."""
    try:
        settings = _email_settings()
    except Exception as exc:
        log.error("Email alerts are not configured: %s", exc)
        return

    with app.app_context():
        conn = db()
        try:
            _ensure_alert_table(conn)
            profiles = conn.execute(
                "SELECT id, profile_json FROM profiles ORDER BY created_at DESC"
            ).fetchall()
            if not profiles:
                log.info("No saved CV profile yet; upload a CV before alerts can run.")
                return

            for row in profiles:
                profile_id = row["id"]
                try:
                    import json
                    candidate = json.loads(row["profile_json"])
                    titles = candidate.get("job_titles", [])
                    discovered = []
                    for country in ("netherlands", "denmark", ""):
                        discovered.extend(discover_jobs(country, True, titles))

                    seen = set()
                    fresh = []
                    for job in discovered:
                        url = str(job.get("url") or "").split("#", 1)[0].strip()
                        if not url or url in seen:
                            continue
                        seen.add(url)
                        exists = conn.execute(
                            "SELECT 1 FROM alerted_jobs WHERE profile_id=? AND job_url=?",
                            (profile_id, url),
                        ).fetchone()
                        if exists:
                            continue
                        score, reason = _deterministic_score(candidate, job)
                        fresh.append((score, reason, job, url))

                    fresh.sort(key=lambda item: item[0], reverse=True)
                    if not fresh:
                        log.info("No new matching jobs for profile %s", profile_id[:6])
                        continue

                    batch = fresh[:30]
                    lines = [
                        "JobHunter AI found new vacancies matching your saved search profile.",
                        "",
                        "Your filters: full-time; Lithuanian-speaking support OR English Service Desk / IT Support; no mandatory Dutch/Danish.",
                        "Netherlands/Denmark: onsite, hybrid or remote. Other countries: remote with worldwide eligibility stated.",
                        "",
                        f"New matches in this email: {len(batch)}",
                        "",
                    ]
                    for index, (score, reason, job, url) in enumerate(batch, 1):
                        lines.extend([
                            f"{index}. {job.get('title', 'Untitled role')}",
                            f"Company: {job.get('company', 'Not listed')}",
                            f"Location: {job.get('location', 'Not specified')}",
                            f"Source: {job.get('source', 'Job board')} | Match estimate: {score}/100",
                            f"Why it matched: {reason}",
                            f"Vacancy: {url}",
                            "Verify the vacancy on the employer's official careers site before sharing personal information.",
                            "",
                        ])
                    lines.extend([
                        "This is an automated alert, not a guarantee that the employer is still hiring or that the listing is genuine.",
                        "To stop alerts, set ENABLE_JOB_ALERTS=false in your deployment variables.",
                    ])
                    _send_email(
                        f"JobHunter AI: {len(batch)} new job match(es)",
                        "\n".join(lines),
                        settings,
                    )
                    now = datetime.now(timezone.utc).isoformat()
                    conn.executemany(
                        "INSERT OR IGNORE INTO alerted_jobs (profile_id, job_url, title, company, alerted_at) VALUES (?, ?, ?, ?, ?)",
                        [(profile_id, item[3], item[2].get("title", ""), item[2].get("company", ""), now) for item in batch],
                    )
                    conn.commit()
                    log.info("Emailed %s new matches for profile %s", len(batch), profile_id[:6])
                except Exception:
                    conn.rollback()
                    log.exception("Alert scan failed for profile %s", profile_id[:6])
        finally:
            conn.close()


def start_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        return
    interval = max(1, int(os.getenv("ALERT_SCAN_INTERVAL_HOURS", "4")))
    _scheduler = BackgroundScheduler(timezone="UTC", daemon=True)
    _scheduler.add_job(
        scan_and_email,
        trigger="interval",
        hours=interval,
        id="personal-job-search-email-alerts",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=datetime.now(timezone.utc) + timedelta(minutes=2),
    )
    _scheduler.start()
    log.info("Personal job email scanner started; interval=%s hours", interval)
