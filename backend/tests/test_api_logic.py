import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "python"))

from poppy_api.main import TaskInput, local_answer, plan_task, authenticate
from fastapi import HTTPException


class BackendLogicTests(unittest.TestCase):
    def test_plan_marks_message_as_sensitive(self):
        result = plan_task(TaskInput(instruction="Send a message to a contact"))
        self.assertTrue(result.requires_confirmation)
        self.assertEqual(result.status, "awaiting_confirmation")

    def test_plan_routes_android_task(self):
        result = plan_task(TaskInput(instruction="Open Settings"))
        self.assertEqual(result.agent, "android")
        self.assertFalse(result.requires_confirmation)

    def test_local_fallback_is_available(self):
        self.assertIn("local fallback", local_answer("Tell me a joke"))

    def test_missing_firebase_project_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as error:
                authenticate("Bearer test-token")
            self.assertEqual(error.exception.status_code, 503)

    def test_missing_bearer_token_is_rejected(self):
        with patch.dict(os.environ, {"FIREBASE_PROJECT_ID": "poppy-test"}, clear=True):
            with self.assertRaises(HTTPException) as error:
                authenticate(None)
            self.assertEqual(error.exception.status_code, 401)

    def test_invalid_firebase_token_is_rejected(self):
        with patch.dict(os.environ, {"FIREBASE_PROJECT_ID": "poppy-test"}, clear=True), patch(
            "poppy_api.main.id_token.verify_firebase_token", side_effect=ValueError("invalid")
        ):
            with self.assertRaises(HTTPException) as error:
                authenticate("Bearer invalid-token")
            self.assertEqual(error.exception.status_code, 401)

    def test_valid_firebase_token_returns_verified_claims(self):
        expected = {"sub": "test-user-123", "aud": "poppy-test"}
        with patch.dict(os.environ, {"FIREBASE_PROJECT_ID": "poppy-test"}, clear=True), patch(
            "poppy_api.main.id_token.verify_firebase_token", return_value=expected
        ) as verify:
            claims = authenticate("Bearer valid-token")
            self.assertEqual(claims, expected)
            verify.assert_called_once()

    def test_wrong_authorization_scheme_is_rejected(self):
        with patch.dict(os.environ, {"FIREBASE_PROJECT_ID": "poppy-test"}, clear=True):
            with self.assertRaises(HTTPException) as error:
                authenticate("Basic abc")
            self.assertEqual(error.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
