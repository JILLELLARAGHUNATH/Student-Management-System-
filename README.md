# Student Management System

A small web-based student record management application built with Python's standard-library HTTP server, SQLite, HTML, and CSS.

## Features

- Add student records with ID, name, department, and year.
- View student records in a table.
- Search student records.
- Update student details.
- Delete student records.
- Store records in a local SQLite database.

## Technology

- Python 3
- `http.server` for the local web server
- SQLite via Python's `sqlite3` module
- HTML and CSS

No third-party Python packages are required by the current implementation.

## Project layout

The application source is inside the nested `Student-Management-System-/` directory:

```text
Student-Management-System-/
├── Student-Management-System-/
│   ├── backend/
│   │   ├── crud.py
│   │   ├── db.py
│   │   ├── main.py
│   │   └── server.py
│   ├── database/
│   │   └── students.db
│   └── frontend/
│       ├── index.html
│       └── styles.css
└── README.md
```

The server currently uses a relative database path (`database/students.db`), so run it from inside the nested application directory.

## Run locally

1. Install Python 3.
2. Clone the repository:

   ```bash
   git clone https://github.com/JILLELLARAGHUNATH/Student-Management-System-.git
   ```

3. Move into the application directory:

   ```bash
   cd Student-Management-System-/Student-Management-System-
   ```

4. Start the server:

   ```bash
   python backend/server.py
   ```

5. Open http://localhost:8082 in your browser.

Stop the server with `Ctrl+C`.

## Database

The application creates/uses the SQLite database at `database/students.db`. Keep a backup before deleting or replacing this file if it contains records you need. Do not commit real student personal information to a public repository.

## Notes

This is a learning/demo project, not a production student information system. The current server does not implement user authentication, role-based access, or production-grade security controls. Do not expose it to the public internet or use it to store sensitive student information without adding appropriate security and privacy protections.

## License

No license file is currently included. Add a license if you intend to permit reuse or redistribution.
