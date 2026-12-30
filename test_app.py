import os
import tempfile
import unittest
from fastapi.testclient import TestClient
import app

class TestTodoApp(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_todos.db")
        os.environ["DB_PATH"] = self.db_path
        app.init_db()
        self.client = TestClient(app.app)

    def tearDown(self):
        self.tmp_dir.cleanup()
        if "DB_PATH" in os.environ:
            del os.environ["DB_PATH"]

    def test_read_root_html(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("Todo App", response.text)

    def test_list_todos_empty(self):
        response = self.client.get("/todos/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_create_todo(self):
        response = self.client.post("/todos/", json={"title": "Test Todo", "description": "Test Desc"})
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["title"], "Test Todo")
        self.assertEqual(data["description"], "Test Desc")
        self.assertFalse(data["completed"])

        response_list = self.client.get("/todos/")
        self.assertEqual(len(response_list.json()), 1)

    def test_get_todo(self):
        create_res = self.client.post("/todos/", json={"title": "Get Me"})
        todo_id = create_res.json()["id"]

        response = self.client.get(f"/todos/{todo_id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Get Me")

        response_missing = self.client.get("/todos/999")
        self.assertEqual(response_missing.status_code, 404)

    def test_update_todo(self):
        create_res = self.client.post("/todos/", json={"title": "Original Title"})
        todo_id = create_res.json()["id"]

        response = self.client.put(f"/todos/{todo_id}", json={"title": "Updated Title", "completed": True})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["title"], "Updated Title")
        self.assertTrue(data["completed"])

        response_missing = self.client.put("/todos/999", json={"title": "Nope"})
        self.assertEqual(response_missing.status_code, 404)

    def test_toggle_todo(self):
        create_res = self.client.post("/todos/", json={"title": "Toggle Me"})
        todo_id = create_res.json()["id"]
        self.assertFalse(create_res.json()["completed"])

        toggle_res1 = self.client.patch(f"/todos/{todo_id}/toggle")
        self.assertEqual(toggle_res1.status_code, 200)
        self.assertTrue(toggle_res1.json()["completed"])

        toggle_res2 = self.client.patch(f"/todos/{todo_id}/toggle")
        self.assertEqual(toggle_res2.status_code, 200)
        self.assertFalse(toggle_res2.json()["completed"])

        toggle_missing = self.client.patch("/todos/999/toggle")
        self.assertEqual(toggle_missing.status_code, 404)

    def test_delete_todo(self):
        create_res = self.client.post("/todos/", json={"title": "Delete Me"})
        todo_id = create_res.json()["id"]

        response = self.client.delete(f"/todos/{todo_id}")
        self.assertEqual(response.status_code, 204)

        response_get = self.client.get(f"/todos/{todo_id}")
        self.assertEqual(response_get.status_code, 404)

        response_missing = self.client.delete("/todos/999")
        self.assertEqual(response_missing.status_code, 404)

if __name__ == "__main__":
    unittest.main()
