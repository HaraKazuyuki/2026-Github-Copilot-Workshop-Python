import unittest

from app import app


class AppTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_index_returns_200(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_index_contains_core_ui_elements(self) -> None:
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertIn("<title>Pomodoro Timer</title>", html)
        self.assertIn("Pomodoro Timer", html)
        self.assertIn("id=\"time-display\"", html)
        self.assertIn("25:00", html)
        self.assertIn("/static/css/styles.css", html)
        self.assertIn("/static/js/app.js", html)

    def test_static_css_is_served(self) -> None:
        response = self.client.get("/static/css/styles.css")
        try:
            self.assertEqual(response.status_code, 200)
            self.assertIn("body", response.get_data(as_text=True))
        finally:
            response.close()

    def test_static_js_is_served(self) -> None:
        response = self.client.get("/static/js/app.js")
        try:
            self.assertEqual(response.status_code, 200)
            self.assertIn("DOMContentLoaded", response.get_data(as_text=True))
        finally:
            response.close()


if __name__ == "__main__":
    unittest.main()