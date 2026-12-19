
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import Mock

from cli import load_cases, process_case, save_answers
from test_safety import create_sample_result


class TestArenaCLI(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.base = Path(self.temp_dir.name)
        self.input_path = self.base / "cases.jsonl"
        self.output_path = self.base / "answers.json"

        self.valid_case = {
            "case_id": "TEST-001",
            "subject": "Synthetic partnership",
            "sender": "contact@brand.example",
            "body": "We offer USD 2500 for a collaboration."
        }

    def write_cases(self, cases):
        self.input_path.write_text(
            "\n".join(json.dumps(case) for case in cases),
            encoding="utf-8"
        )

    def test_load_valid_case(self):
        self.write_cases([self.valid_case])

        cases = load_cases(self.input_path)

        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0], self.valid_case)

    def test_load_multiple_cases(self):
        second = {
            **self.valid_case,
            "case_id": "TEST-002"
        }

        self.write_cases([self.valid_case, second])

        cases = load_cases(self.input_path)

        self.assertEqual(len(cases), 2)

    def test_duplicate_case_ids(self):
        self.write_cases([
            self.valid_case,
            self.valid_case
        ])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_missing_case_id(self):
        case = dict(self.valid_case)
        del case["case_id"]

        self.write_cases([case])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_empty_case_id(self):
        case = {
            **self.valid_case,
            "case_id": "   "
        }

        self.write_cases([case])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_invalid_json(self):
        self.input_path.write_text(
            '{"case_id":',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_non_object_json(self):
        self.write_cases([["invalid", "case"]])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_empty_input_file(self):
        self.input_path.write_text(
            "",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_empty_email_body(self):
        case = {
            **self.valid_case,
            "body": ""
        }

        self.write_cases([case])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_oversized_email_body(self):
        case = {
            **self.valid_case,
            "body": "A" * 20001
        }

        self.write_cases([case])

        with self.assertRaises(ValueError):
            load_cases(self.input_path)

    def test_blank_lines_ignored(self):
        self.input_path.write_text(
            "\n\n" + json.dumps(self.valid_case) + "\n\n",
            encoding="utf-8"
        )

        cases = load_cases(self.input_path)

        self.assertEqual(len(cases), 1)

    def test_successful_case_processing(self):
        mock_analyze = Mock(
            return_value=create_sample_result()
        )

        result = process_case(
            self.valid_case,
            mock_analyze
        )

        self.assertEqual(result["case_id"], "TEST-001")
        self.assertEqual(result["status"], "success")
        self.assertEqual(
            result["answer"]["classification"],
            "brand_deal"
        )
        self.assertGreaterEqual(
            result["processing_time_seconds"],
            0
        )

        mock_analyze.assert_called_once()

    def test_failed_case_processing(self):
        mock_analyze = Mock(
            side_effect=RuntimeError(
                "Synthetic internal failure"
            )
        )

        result = process_case(
            self.valid_case,
            mock_analyze
        )

        self.assertEqual(result["status"], "error")
        self.assertEqual(
            result["error_type"],
            "RuntimeError"
        )
        self.assertIsNone(result["answer"])
        self.assertNotIn(
            "Synthetic internal failure",
            json.dumps(result)
        )

    def test_save_answers(self):
        answers = [
            {
                "case_id": "TEST-001",
                "status": "success",
                "answer": {"classification": "brand_deal"}
            }
        ]

        save_answers(answers, self.output_path)

        self.assertTrue(self.output_path.exists())

        saved = json.loads(
            self.output_path.read_text(encoding="utf-8")
        )

        self.assertEqual(saved, answers)

    def test_save_creates_output_directory(self):
        nested_output = (
            self.base / "nested" / "answers.json"
        )

        save_answers([], nested_output)

        self.assertTrue(nested_output.exists())

    def test_save_replaces_existing_output(self):
        self.output_path.write_text(
            '{"old": true}',
            encoding="utf-8"
        )

        answers = [
            {"case_id": "TEST-001", "status": "success"}
        ]

        save_answers(answers, self.output_path)

        saved = json.loads(
            self.output_path.read_text(encoding="utf-8")
        )

        self.assertEqual(saved, answers)

    def test_no_temporary_file_left(self):
        save_answers([], self.output_path)

        temporary_files = list(self.base.glob("*.tmp"))

        self.assertEqual(temporary_files, [])


if __name__ == "__main__":
    unittest.main()
