import unittest

from server import StudentHandler


class GenerateHtmlTests(unittest.TestCase):
    def setUp(self):
        self.handler = StudentHandler.__new__(StudentHandler)

    def test_student_values_are_html_escaped(self):
        students = [{
            "id": 7,
            "name": '"><script>alert("xss")</script>',
            "department": "<img src=x onerror=alert(1)>",
            "year": 2,
        }]

        page = self.handler.generate_html(students)

        self.assertNotIn("<script>", page)
        self.assertNotIn("<img src=x", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("&lt;img", page)
        self.assertIn("&quot;&gt;", page)

    def test_search_value_is_escaped_and_preserved(self):
        page = self.handler.generate_html([], '"><script>')

        self.assertIn('value="&quot;&gt;&lt;script&gt;"', page)
        self.assertNotIn('value=""><script>', page)

    def test_empty_student_list_renders(self):
        page = self.handler.generate_html([])

        self.assertIn("<h2>Students List</h2>", page)
        self.assertIn("<table>", page)


if __name__ == "__main__":
    unittest.main()
