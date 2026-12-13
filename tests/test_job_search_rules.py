import unittest
from job_search_rules import filter_job

def sample(**overrides):
    item = {"title":"Service Desk Analyst L1","company":"Example Technology Ltd","location":"Amsterdam, Netherlands","url":"https://careers.example.com/jobs/123","source":"Example","description":"Full-time permanent role. English is the working language. One year of service desk experience preferred. No degree required.","employment_type":"full_time","candidate_required_location":"Netherlands"}
    item.update(overrides)
    return item

class SearchRulesTests(unittest.TestCase):
    def test_netherlands_onsite_full_time_it_role_allowed(self):
        self.assertTrue(filter_job(sample(), "netherlands"))
    def test_danish_language_requirement_rejected(self):
        self.assertFalse(filter_job(sample(description="Full-time. Danish is required."), "denmark"))
    def test_must_be_fluent_in_dutch_rejected(self):
        self.assertFalse(filter_job(sample(description="Full-time. Must be fluent in Dutch."), "netherlands"))
    def test_part_time_rejected(self):
        self.assertFalse(filter_job(sample(employment_type="part_time"), "netherlands"))
    def test_ai_training_rejected(self):
        self.assertFalse(filter_job(sample(title="AI Trainer - Service Desk Data"), "netherlands"))
    def test_translation_rejected(self):
        self.assertFalse(filter_job(sample(title="Lithuanian Translator"), "netherlands"))
    def test_mandatory_degree_rejected(self):
        self.assertFalse(filter_job(sample(description="Full-time. Bachelor's degree required."), "netherlands"))
    def test_other_country_requires_worldwide_remote(self):
        self.assertFalse(filter_job(sample(location="Berlin, Germany", candidate_required_location="Germany"), ""))
    def test_worldwide_remote_allowed(self):
        self.assertTrue(filter_job(sample(location="Remote", candidate_required_location="Worldwide"), ""))
    def test_missing_full_time_evidence_rejected(self):
        self.assertFalse(filter_job(sample(description="Service desk support position.", employment_type=""), "netherlands"))

if __name__ == "__main__":
    unittest.main()
