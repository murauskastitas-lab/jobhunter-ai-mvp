# JobHunter AI MVP v1

Personal job discovery and matching tool.

## Personal search profile

- Netherlands and Denmark: remote, hybrid or onsite; no employer visa-sponsorship filter.
- Other countries: fully remote roles only, and the listing must explicitly indicate worldwide eligibility.
- Full-time / permanent employment only.
- Lithuanian-speaking support roles, or English-language Service Desk / IT Support roles suitable for around one year of experience.
- Exclude mandatory Dutch/Danish, mandatory university degrees, clearly senior roles, part-time, freelance/gig, temporary, AI-training/data-labeling, translation and interpreter work.
- Salary target: €2,500 gross/month; a preference, not a hard rejection threshold.

## Automatic email alerts

A background scanner runs every four hours when enabled. It scans the Netherlands, Denmark and worldwide-remote listings, compares vacancies against every saved CV profile, and emails a digest containing only newly discovered matches. It starts two minutes after the service starts. A SQLite table prevents repeat alerts for the same profile and vacancy URL.

### Railway variables

Set these in the Railway service's Variables panel:

- `ENABLE_JOB_ALERTS=true`
- `JOB_ALERT_EMAIL=your-destination-email@example.com`
- `SMTP_HOST=...`
- `SMTP_PORT=587` (or 465 when using SSL)
- `SMTP_USER=...`
- `SMTP_PASSWORD=...`
- Optional: `EMAIL_FROM=...`, `SMTP_USE_SSL=true` for port 465, `ALERT_SCAN_INTERVAL_HOURS=4`

Use an email provider's SMTP credentials or app password, not your normal mailbox password where app passwords are supported. Keep all credentials in Railway Variables; never commit them to GitHub.

### Persistence and deployment

Attach a Railway Volume mounted at `/data` and set `DATABASE_PATH=/data/jobhunter.db`. This preserves saved CV profiles and sent-alert history across redeploys. Keep the web service at one Gunicorn worker because the scheduler runs in-process; multiple workers would start duplicate schedulers.

The scanner needs at least one CV profile uploaded in the app. It does not submit applications. Employer legitimacy and vacancy availability must still be checked on the employer's official careers page.

## Current public job sources

The app uses public job-board APIs (Arbeitnow, Remotive and Jobicy; Adzuna is optional when API credentials are supplied). Coverage is not exhaustive, and worldwide eligibility is only accepted when the listing text makes it explicit.
