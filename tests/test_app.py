import unittest

import app


class ApplicationSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.app.test_client()

    def test_login_page_is_available(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Sign in to AI-KAELP", response.data)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_dashboard_requires_login(self):
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 302)

    def test_role_dashboards_render(self):
        for role in ("SUBEB", "LGEA", "HEADTEACHER", "TEACHER"):
            with self.subTest(role=role):
                with self.client.session_transaction() as flask_session:
                    flask_session["user_id"] = 1
                    flask_session["fullname"] = "Test User"
                    flask_session["role"] = role
                    flask_session["lgea_id"] = None
                    flask_session["school_id"] = None
                    flask_session["teacher_id"] = None
                response = self.client.get("/dashboard")
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"Needs attention", response.data)


if __name__ == "__main__":
    unittest.main()
