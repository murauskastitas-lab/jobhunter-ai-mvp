# JobHunter AI MVP v1

Upload CV -> AI profile check -> choose location/remote -> discover public job opportunities -> AI match scoring -> personalized application drafts.

This MVP uses public job APIs (Arbeitnow and Remotive) rather than scraping protected websites or bypassing CAPTCHAs. It intentionally leaves bulk unsolicited email automation disabled; application drafts are generated for review. Add authentication, usage limits, privacy controls, provider-specific application integrations, and compliant outreach before production scale.

Railway variables: OPENAI_API_KEY and optionally OPENAI_MODEL=gpt-5-mini.


## Personal search profile

The private-use search rules are stored in `job_search_profile.json` and enforced by `job_search_rules.py`. Netherlands and Denmark roles may be remote, hybrid or onsite. Roles elsewhere must be fully remote and explicitly open to worldwide applicants. The filter prioritizes full-time permanent employment, Lithuanian-language support roles, or English-language Service Desk / IT Support roles; it excludes gigs, freelance work, AI-training/data-labeling, translation/interpreting, mandatory Dutch/Danish, and mandatory degree requirements. Sponsorship is not a filter for Netherlands or Denmark because the candidate is an EU citizen. Listings with unclear full-time status or worldwide eligibility are held out rather than assumed eligible.

The current app still runs searches when you open it and click Find Jobs. Continuous background checks and notifications require a separate scheduled worker and a notification destination; this commit does not claim those are running yet.


## Personal search profile

The personal-use search rules are stored in `job_search_profile.json` and enforced by `job_search_rules.py`. Netherlands and Denmark roles may be remote, hybrid or onsite. Roles elsewhere must be fully remote and explicitly open to worldwide applicants. The filter prioritizes full-time employment, Lithuanian-language support roles, or English-language Service Desk / IT Support roles; it excludes gigs, freelance work, AI-training/data-labeling, translation/interpreting, mandatory Dutch/Danish, and mandatory degree requirements. Sponsorship is not a filter for Netherlands or Denmark because the candidate is an EU citizen. Listings with unclear full-time status or worldwide eligibility are held out rather than assumed eligible.

The app currently searches when opened and the user clicks Find Jobs. Continuous background checks and notifications require a separate scheduled worker and a notification destination; they are not deployed by this profile update.
