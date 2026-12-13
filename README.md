# JobHunter AI MVP v1

Upload CV -> AI profile check -> choose location/remote -> discover public job opportunities -> AI match scoring -> personalized application drafts.

This MVP uses public job APIs (Arbeitnow, Remotive and Jobicy; Adzuna is optional) rather than scraping protected websites or bypassing CAPTCHAs. Application drafts are generated for review; automatic applications and bulk email are not enabled.

## Personal search profile

The personal-use search rules are stored in `job_search_profile.json` and enforced by `job_search_rules.py`.

- Netherlands and Denmark: remote, hybrid or onsite roles; no sponsorship filter.
- Other locations: fully remote roles only, with worldwide applicant eligibility explicitly indicated.
- Full-time/permanent employment only.
- Lithuanian-speaking support roles, or English-language Service Desk / IT Support roles suitable for around one year of experience.
- Exclude mandatory Dutch/Danish, mandatory university degrees, clearly senior roles, part-time, freelance/gig, temporary, AI-training/data-labeling, translation and interpreter work.
- Salary target: €2,500 gross/month; treated as a preference rather than a hard rejection threshold.

The filter rejects listings where full-time status or worldwide eligibility cannot be confirmed. Employer legitimacy cannot be guaranteed by an aggregator: review the employer's official careers page before applying.

## Automation status

The current app searches when opened and the user clicks **Find jobs**. Continuous background checks and notifications require a scheduled worker and a notification destination; they are not included in this update.

Railway variables: `OPENAI_API_KEY` and optionally `OPENAI_MODEL=gpt-5-mini`.
