import html
import http.server
import socketserver
import urllib.parse
import webbrowser

from db import create_table
from crud import create_student, read_students, update_student, delete_student, search_students

PORT = 8082


class StudentHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/frontend/styles.css':
            try:
                with open('frontend/styles.css', 'rb') as css_file:
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/css; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(css_file.read())
            except FileNotFoundError:
                self.send_error(404)
            return

        parsed_path = urllib.parse.urlsplit(self.path)
        if parsed_path.path == '/':
            query_params = urllib.parse.parse_qs(parsed_path.query)
            search_query = query_params.get('search', [''])[0]
            students = search_students(search_query) if search_query else read_students()

            page = self.generate_html(students, search_query)
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(page.encode('utf-8'))
            return

        self.send_error(404)

    def do_POST(self):
        route = urllib.parse.urlsplit(self.path).path
        try:
            content_length = int(self.headers.get('Content-Length', '0'))
            if content_length < 0 or content_length > 16_384:
                self.send_error(413, 'Form submission is too large.')
                return

            post_data = self.rfile.read(content_length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'), max_num_fields=20)

            if route == '/add':
                student_id = int(data['id'][0])
                name = data['name'][0].strip()
                department = data['department'][0].strip()
                year = int(data['year'][0])
                if not name or not department:
                    raise ValueError('Name and department are required.')
                create_student(student_id, name, department, year)

            elif route.startswith('/update/'):
                student_id = int(route.rsplit('/', 1)[1])
                name = data.get('name', [None])[0]
                department = data.get('department', [None])[0]
                year_value = data.get('year', [''])[0]
                year = int(year_value) if year_value else None
                update_student(
                    student_id,
                    name=name.strip() if name is not None else None,
                    department=department.strip() if department is not None else None,
                    year=year,
                )

            elif route.startswith('/delete/'):
                student_id = int(route.rsplit('/', 1)[1])
                delete_student(student_id)

            else:
                self.send_error(404)
                return

            self.send_response(303)
            self.send_header('Location', '/')
            self.end_headers()

        except (KeyError, IndexError, ValueError, UnicodeDecodeError):
            self.send_error(400, 'Invalid form data. Check the submitted fields.')
        except Exception:
            # Keep database and internal exception details out of HTTP responses.
            self.send_error(400, 'The student record could not be saved.')

    def generate_html(self, students, search_value=''):
        rows = []
        for student in students:
            student_id = html.escape(str(student['id']), quote=True)
            name = html.escape(str(student['name']), quote=True)
            department = html.escape(str(student['department']), quote=True)
            year = html.escape(str(student['year']), quote=True)
            rows.append(f"""
            <tr>
                <td>{student_id}</td>
                <td>{name}</td>
                <td>{department}</td>
                <td>{year}</td>
                <td class="actions">
                    <form action="/update/{student_id}" method="post" class="update-form">
                        <input type="text" name="name" placeholder="Name" value="{name}">
                        <input type="text" name="department" placeholder="Dept" value="{department}">
                        <input type="number" name="year" placeholder="Year" value="{year}">
                        <button type="submit" class="btn">Update</button>
                    </form>
                    <form action="/delete/{student_id}" method="post" class="delete-form">
                        <button type="submit" class="btn btn-danger">Delete</button>
                    </form>
                </td>
            </tr>
            """)

        safe_search_value = html.escape(str(search_value), quote=True)
        student_rows = ''.join(rows)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Student Management System</title>
<link rel="stylesheet" href="/frontend/styles.css">
</head>
<body>
<div class="container">
    <div class="header"><h1>Student Management System</h1></div>
    <div class="content">
        <form action="/add" method="post" class="add-form">
            <h2>Add New Student</h2>
            <div class="form-group">
                <div class="form-field">
                    <label for="id">Student ID</label>
                    <input type="number" id="id" name="id" required>
                </div>
                <div class="form-field">
                    <label for="name">Name</label>
                    <input type="text" id="name" name="name" required>
                </div>
                <div class="form-field">
                    <label for="department">Department</label>
                    <input type="text" id="department" name="department" required>
                </div>
                <div class="form-field">
                    <label for="year">Year</label>
                    <input type="number" id="year" name="year" required>
                </div>
                <button type="submit" class="btn">Add Student</button>
            </div>
        </form>
        <form action="/" method="get" class="search-form">
            <h2>Search Students</h2>
            <div class="form-group">
                <div class="form-field">
                    <label for="search">Search by ID, Name, Department, or Year</label>
                    <input type="text" id="search" name="search" placeholder="Enter search term..." value="{safe_search_value}">
                </div>
                <button type="submit" class="btn">Search</button>
            </div>
        </form>
        <div class="students-section">
            <h2>Students List</h2>
            <table>
                <tr><th>ID</th><th>Name</th><th>Department</th><th>Year</th><th>Actions</th></tr>
                {student_rows}
            </table>
        </div>
    </div>
</div>
</body>
</html>"""


if __name__ == "__main__":
    create_table()
    url = f"http://127.0.0.1:{PORT}"
    print(f"Server started. Open: {url}")
    webbrowser.open(url)
    # Bind only to loopback: this demo has no authentication and is not a
    # network-facing student-record service.
    with socketserver.TCPServer(("127.0.0.1", PORT), StudentHandler) as httpd:
        print(f"Serving at {url}")
        httpd.serve_forever()
