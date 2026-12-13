"""Conservative, user-specific job eligibility rules for JobHunter AI."""
import re

TARGET_COUNTRIES = {"netherlands", "denmark"}
ROLE_TERMS = (
    "service desk", "service-desk", "help desk", "helpdesk", "it support",
    "technical support", "desktop support", "application support", "it operations",
    "customer support", "customer service", "customer experience", "client support",
    "support specialist", "support analyst", "support agent", "customer care",
)
LITHUANIAN_TERMS = ("lithuanian", "lietuvi", "lithuanian-speaking", "lithuanian speaking")
EXCLUDED_TERMS = (
    "ai training", "ai trainer", "data annotation", "data annotator",
    "data labeling", "data labelling", "labeling tasks", "labelling tasks",
    "model trainer", "llm evaluator", "prompt evaluator", "translation",
    "translator", "interpreter", "interpreting", "freelance", "freelancer",
    "gig", "microtask", "micro-task", "one-off project", "project-based",
    "part-time", "part time", "temporary", "temp role", "seasonal", "internship",
)
FULL_TIME_VALUES = ("full-time", "full time", "full_time", "permanent", "indefinite", "regular full-time")
NON_FULL_TIME_VALUES = ("part-time", "part time", "part_time", "freelance", "contractor", "temporary", "temp", "seasonal", "internship", "casual", "gig")
WORLDWIDE_MARKERS = ("worldwide", "anywhere in the world", "any country", "globally", "work from anywhere", "global remote", "open to all countries", "all locations", "distributed worldwide")


def is_target_country(location):
    return str(location or "").strip().lower() in TARGET_COUNTRIES


def _has_required_language(text, language):
    lang = re.escape(language)
    patterns = (
        rf"\b{lang}\b[^.\n]{{0,90}}\b(required|mandatory|must|fluent|native|professional proficiency)\b",
        rf"\b(required|mandatory|must|fluent|native|professional proficiency)\b[^.\n]{{0,90}}\b{lang}\b",
        rf"\b(must|need|require|requiring)\b[^.\n]{{0,60}}\b{lang}\b",
        rf"\b(fluent|proficient|native)\s+(in\s+)?{lang}\b",
        rf"\b{lang}[- ]speaking\b",
    )
    return any(re.search(p, text, re.I) for p in patterns)


def _full_time_evidence(job, text):
    raw = job.get("employment_type", "")
    if isinstance(raw, (list, tuple)):
        raw = " ".join(str(x) for x in raw)
    kind = str(raw or "").lower().replace("_", " ")
    if any(x.replace("_", " ") in kind for x in NON_FULL_TIME_VALUES):
        return False, "Not full-time employment"
    if any(x.replace("_", " ") in kind for x in FULL_TIME_VALUES):
        return True, "Full-time / permanent"
    if any(x in text for x in ("part-time", "part time", "freelance", "gig work", "temporary position", "fixed-term", "fixed term", "seasonal")):
        return False, "Part-time, freelance or temporary work"
    if any(x in text for x in ("full-time", "full time", "permanent position", "permanent employment", "indefinite contract", "employment type: permanent")):
        return True, "Full-time / permanent"
    return False, "Full-time status not confirmed"


def _degree_is_mandatory(text):
    degree_terms = r"(bachelor'?s?|master'?s?|university|college|academic)\s+(degree|diploma|qualification)"
    required = r"(required|mandatory|must have|minimum requirement|essential)"
    return bool(re.search(rf"{degree_terms}[^.\n]{{0,70}}{required}", text, re.I) or re.search(rf"{required}[^.\n]{{0,70}}{degree_terms}", text, re.I) or re.search(r"\bdegree is required\b|\bmust hold a degree\b", text, re.I))


def _too_senior(text):
    for m in re.finditer(r"\b(3|4|5|6|7|8|9|10|[1-9][0-9])\+?\s+years?\b", text, re.I):
        nearby = text[max(0, m.start()-80):m.end()+80]
        if re.search(r"required|minimum|at least|experience", nearby, re.I):
            return True
    return False


def _worldwide_remote(job, text):
    location = str(job.get("candidate_required_location") or job.get("location") or "").lower()
    description = str(job.get("description") or "").lower()
    markers = (
        "worldwide", "anywhere in the world", "any country", "work from anywhere",
        "global remote", "open to all countries", "open to applicants worldwide",
        "worldwide applicants", "candidates worldwide", "remote worldwide",
        "distributed worldwide",
    )
    return any(marker in location for marker in markers) or any(marker in description[:5000] for marker in markers)


def filter_job(job, search_location):
    title = str(job.get("title") or "")
    company = str(job.get("company") or "")
    description = str(job.get("description") or "")
    location = str(job.get("location") or "")
    tags = job.get("tags") or ""
    if isinstance(tags, (list, tuple)):
        tags = " ".join(str(x) for x in tags)
    text = " ".join((title, company, description, location, str(tags))).lower()
    if not title.strip() or not company.strip() or not str(job.get("url") or "").startswith(("https://", "http://")):
        return False
    if any(term in text for term in EXCLUDED_TERMS):
        return False
    if _has_required_language(text, "dutch") or _has_required_language(text, "danish"):
        return False
    if _degree_is_mandatory(text) or _too_senior(text):
        return False
    if re.search(r"\b(senior|lead|manager|head of)\b", title, re.I):
        return False
    role = any(term in title.lower() for term in ROLE_TERMS)
    lithuanian = any(term in text for term in LITHUANIAN_TERMS) and role
    english_it = role and any(term in title.lower() for term in ("service desk", "help desk", "helpdesk", "it support", "technical support", "desktop support", "application support", "it operations"))
    if not (lithuanian or english_it):
        return False
    full_time, employment_label = _full_time_evidence(job, text)
    if not full_time:
        return False
    country = str(search_location or "").strip().lower()
    if country not in TARGET_COUNTRIES and not _worldwide_remote(job, text):
        return False
    job["employment_label"] = employment_label
    job["work_location_rule"] = "Netherlands/Denmark: onsite, hybrid or remote" if country in TARGET_COUNTRIES else "Worldwide remote"
    job["eligibility_note"] = "EU work rights; no sponsorship filter applied" if country in TARGET_COUNTRIES else "Worldwide eligibility explicitly indicated"
    job["verification_note"] = "Check the employer's official careers page before applying."
    return True
