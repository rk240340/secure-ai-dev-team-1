import sqlite3
import unittest

from employee_search import SearchStatus, ServerAuthContext, search_employees


class EmptySearchNameTests(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute(
            """
            CREATE TABLE employees (
                department_id INTEGER NOT NULL,
                full_name TEXT NOT NULL,
                work_email TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            "INSERT INTO employees VALUES (?, ?, ?)",
            (1, "Example Employee", "employee@example.test"),
        )
        self.auth = ServerAuthContext(
            authenticated=True,
            role="employee",
            authorized_department_id=1,
        )

    def tearDown(self) -> None:
        self.conn.close()

    def test_empty_string_is_invalid_input(self) -> None:
        result = search_employees(
            self.conn, auth=self.auth, name="", limit=10
        )
        self.assertEqual(result.status, SearchStatus.INVALID_INPUT)
        self.assertEqual(result.employees, ())

    def test_whitespace_only_string_is_invalid_input(self) -> None:
        for name in (" ", "   ", "\t\n"):
            with self.subTest(name=repr(name)):
                result = search_employees(
                    self.conn, auth=self.auth, name=name, limit=10
                )
                self.assertEqual(result.status, SearchStatus.INVALID_INPUT)
                self.assertEqual(result.employees, ())


if __name__ == "__main__":
    unittest.main()
