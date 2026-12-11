import unittest
from datetime import date, timedelta
from app.assistant import MedicalRecordsAssistant

class TestMedicalRecordsAssistant(unittest.TestCase):
    def setUp(self):
        self.bot = MedicalRecordsAssistant()
        self.bot.start()
        self.past_start = "2024-01-01"
        self.past_end = "2024-02-15"

    def complete(self):
        self.bot.respond("lab reports")
        self.bot.respond(f"{self.past_start} to {self.past_end}")
        return self.bot.respond("patient portal")

    def test_start_creates_conversation(self):
        self.assertIn("synthetic", self.bot.start().lower())
        self.assertIsNotNone(self.bot.get_state())

    def test_missing_record_type_prompts(self):
        answer = self.bot.respond(f"{self.past_start} to {self.past_end}")
        self.assertIn("record type", answer.lower())

    def test_missing_dates_prompts(self):
        answer = self.bot.respond("lab reports")
        self.assertIn("start date", answer.lower())

    def test_missing_delivery_prompts(self):
        self.bot.respond("lab reports")
        self.bot.respond(f"{self.past_start} to {self.past_end}")
        answer = self.bot.respond("I am still deciding")
        self.assertIn("delivery preference", answer.lower())

    def test_complete_request_builds_checklist(self):
        answer = self.complete()
        self.assertIn("Draft request ready", answer)
        self.assertIn("Sample-policy", answer)
        self.assertEqual(self.bot.get_state()["status"], "ready_for_review")

    def test_record_type_correction_preserves_other_fields(self):
        self.complete()
        before = self.bot.get_state()
        answer = self.bot.respond("change to imaging reports")
        after = self.bot.get_state()
        self.assertIn("Updated record type", answer)
        self.assertEqual(after["record_type"], "imaging reports")
        self.assertEqual(after["start_date"], before["start_date"])
        self.assertEqual(after["delivery_preference"], before["delivery_preference"])
        self.assertEqual(after["request_id"], before["request_id"])

    def test_delivery_correction(self):
        self.complete()
        self.bot.respond("change delivery to paper copy")
        self.assertEqual(self.bot.get_state()["delivery_preference"], "paper copy")

    def test_invalid_calendar_date_rejected(self):
        answer = self.bot.respond("lab reports 2024-02-30 to 2024-03-01")
        self.assertIn("valid calendar date", answer.lower())

    def test_reversed_date_range_rejected(self):
        answer = self.bot.respond("2024-05-01 to 2024-04-01")
        self.assertIn("on or before", answer.lower())

    def test_future_end_date_rejected(self):
        future = (date.today() + timedelta(days=10)).isoformat()
        answer = self.bot.respond(f"2024-01-01 to {future}")
        self.assertIn("future", answer.lower())

    def test_unrecognized_input_does_not_fill_slot(self):
        self.bot.respond("hello there")
        self.assertIsNone(self.bot.get_state()["record_type"])

    def test_reset_clears_state(self):
        self.bot.respond("lab reports")
        answer = self.bot.reset()
        self.assertIn("reset", answer.lower())
        self.assertIsNone(self.bot.get_state())

    def test_empty_input_handled(self):
        answer = self.bot.respond("   ")
        self.assertIn("please enter", answer.lower())

if __name__ == "__main__":
    unittest.main()
