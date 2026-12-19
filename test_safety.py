import unittest

from schemas import EmailAnalysis
from safety import enforce_safety, SIGNATURE
from validators import validate_email_input


def create_sample_result():
    """Create a fresh synthetic AI response for testing."""

    return EmailAnalysis.model_validate({
        "classification": "brand_deal",
        "priority": "medium",
        "summary": "Synthetic collaboration offer.",
        "risk_level": "low",
        "risk_indicators": [],
        "deal_details": {
            "brand_name": "TestBrand",
            "contact_name": "Sarah",
            "creator_name": "Emma",
            "campaign_name": None,
            "compensation_amount": 2500,
            "currency": "USD",
            "compensation_type": "paid",
            "deliverables": ["2 Instagram Reels"],
            "platforms": ["Instagram"],
            "campaign_deadline": None,
            "usage_rights": None,
            "exclusivity": None,
            "additional_requirements": []
        },
        "missing_fields": ["campaign_deadline"],
        "recommended_action": "request_clarification",
        "reply": {
            "subject": "Re: Collaboration",
            "body": (
                "Thank you for sharing the proposal."
                "\n\n" + SIGNATURE
            )
        }
    })


class TestInputValidation(unittest.TestCase):

    def test_valid_input(self):
        result = validate_email_input(
            "Campaign", "Sarah", "Hello Emma"
        )
        self.assertEqual(
            result, ("Campaign", "Sarah", "Hello Emma")
        )

    def test_whitespace_normalization(self):
        result = validate_email_input(
            " Campaign ", " Sarah ", " Hello Emma "
        )
        self.assertEqual(
            result, ("Campaign", "Sarah", "Hello Emma")
        )

    def test_empty_body(self):
        with self.assertRaises(ValueError):
            validate_email_input("Campaign", "Sarah", "")

    def test_whitespace_only_body(self):
        with self.assertRaises(ValueError):
            validate_email_input("Campaign", "Sarah", "   ")

    def test_optional_subject_and_sender(self):
        result = validate_email_input("", "", "Hello")
        self.assertEqual(result, ("", "", "Hello"))

    def test_invalid_subject_type(self):
        with self.assertRaises(ValueError):
            validate_email_input(123, "Sarah", "Hello")

    def test_invalid_sender_type(self):
        with self.assertRaises(ValueError):
            validate_email_input("Campaign", None, "Hello")

    def test_invalid_body_type(self):
        with self.assertRaises(ValueError):
            validate_email_input("Campaign", "Sarah", None)

    def test_subject_too_long(self):
        with self.assertRaises(ValueError):
            validate_email_input("a" * 501, "", "Hello")

    def test_sender_too_long(self):
        with self.assertRaises(ValueError):
            validate_email_input("", "a" * 301, "Hello")

    def test_body_too_long(self):
        with self.assertRaises(ValueError):
            validate_email_input("", "", "a" * 20001)

    def test_maximum_allowed_lengths(self):
        result = validate_email_input(
            "a" * 500,
            "b" * 300,
            "c" * 20000
        )
        self.assertEqual(len(result[0]), 500)
        self.assertEqual(len(result[1]), 300)
        self.assertEqual(len(result[2]), 20000)


class TestSafetyLayer(unittest.TestCase):

    def test_legitimate_reply_preserved(self):
        result = enforce_safety(create_sample_result())
        self.assertIsNotNone(result.reply)

    def test_spam_reply_suppressed(self):
        result = create_sample_result()
        result.classification = "spam"

        result = enforce_safety(result)

        self.assertIsNone(result.reply)
        self.assertEqual(result.recommended_action, "ignore")
        self.assertEqual(result.priority, "low")
        self.assertEqual(result.missing_fields, [])

    def test_scam_reply_suppressed(self):
        result = create_sample_result()
        result.classification = "suspected_scam"

        result = enforce_safety(result)

        self.assertIsNone(result.reply)
        self.assertEqual(
            result.recommended_action, "verify_sender"
        )
        self.assertEqual(result.risk_level, "high")
        self.assertEqual(result.priority, "high")
        self.assertEqual(result.missing_fields, [])

    def test_high_risk_reply_suppressed(self):
        result = create_sample_result()
        result.risk_level = "high"

        result = enforce_safety(result)

        self.assertIsNone(result.reply)
        self.assertEqual(
            result.recommended_action, "verify_sender"
        )
        self.assertEqual(result.priority, "high")

    def test_ignore_action_suppresses_reply(self):
        result = create_sample_result()
        result.recommended_action = "ignore"

        result = enforce_safety(result)

        self.assertIsNone(result.reply)

    def test_other_clears_missing_fields(self):
        result = create_sample_result()
        result.classification = "other"

        result = enforce_safety(result)

        self.assertEqual(result.missing_fields, [])

    def test_empty_reply_subject(self):
        result = create_sample_result()
        result.reply.subject = " "

        with self.assertRaises(ValueError):
            enforce_safety(result)

    def test_empty_reply_body(self):
        result = create_sample_result()
        result.reply.body = " "

        with self.assertRaises(ValueError):
            enforce_safety(result)

    def test_invalid_signature(self):
        result = create_sample_result()
        result.reply.body = "Thank you for your offer."

        with self.assertRaises(ValueError):
            enforce_safety(result)

    def test_reply_word_limit(self):
        result = create_sample_result()
        result.reply.body = (
            "word " * 150 + "\n\n" + SIGNATURE
        )

        with self.assertRaises(ValueError):
            enforce_safety(result)

    def test_reply_whitespace_normalization(self):
        result = create_sample_result()
        result.reply.subject = " Re: Collaboration "
        result.reply.body = " " + result.reply.body + " "

        result = enforce_safety(result)

        self.assertEqual(
            result.reply.subject, "Re: Collaboration"
        )
        self.assertTrue(result.reply.body.endswith(SIGNATURE))
        self.assertEqual(
            result.reply.body, result.reply.body.strip()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
