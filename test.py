import unittest
from app import app

class TestUsers(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
    def test_login_successful(self):
        response=self.client.post(
            "/login",
            json={
                "username":"Lovika Sri",
                "password":"Lovi@123"
            }
        )
        self.assertEqual(
            response.status_code,
            200
        )
    def test_login_failed(self):
        response=self.client.post(
            "/login",
            json={
                "username":"wrong",
                "password":"wrong"
            }
        )
        self.assertEqual(
            response.status_code,
            400
        )
if __name__=="__main__":
    unittest.main()