# CodeCraftHub

A simple REST API for tracking courses you want to learn — built with **Flask**
and a **JSON file** instead of a database. This project is designed as a
beginner-friendly introduction to REST API concepts: routes, HTTP methods,
status codes, and request/response bodies.

There's no login system, no database setup, and no complicated configuration.
Just Python, Flask, and a text file.

---

## 1. Project Overview

CodeCraftHub lets you keep a personal list of courses you're learning or plan
to learn. For each course you track:

- **name** — the course title
- **description** — what it's about
- **target_date** — the date you want to finish it by (`YYYY-MM-DD`)
- **status** — `"Not Started"`, `"In Progress"`, or `"Completed"`

All data is stored in a single file, `courses.json`, which the app creates
automatically the first time it runs. There's no database server to install
or configure — this keeps the focus on learning how REST APIs work rather
than on infrastructure.

---

## 2. Features

- Full CRUD (Create, Read, Update, Delete) support for courses
- Data persisted in a human-readable JSON file — open it in any text editor
- Auto-generated `id` (starting at 1) and `created_at` timestamp for every course
- Input validation with clear, specific error messages
- Consistent JSON responses and proper HTTP status codes (`200`, `201`, `400`, `404`, `405`, `500`)
- No dependencies beyond Flask — no database, no auth, no build step

---

## 3. Installation

### Prerequisites

- Python 3.7 or later installed (`python3 --version` to check)
- `pip` (comes with Python)

### Step-by-step

1. **Get the project files** (if you haven't already, make sure you're in the `codecrafthub` folder):
   ```bash
   cd codecrafthub
   ```

2. **(Recommended) Create a virtual environment.** This keeps CodeCraftHub's
   dependencies separate from other Python projects on your machine:
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment:**
   ```bash
   # macOS / Linux
   source venv/bin/activate

   # Windows (Command Prompt)
   venv\Scripts\activate.bat

   # Windows (PowerShell)
   venv\Scripts\Activate.ps1
   ```
   Your terminal prompt should now show `(venv)` at the start of the line.

4. **Install Flask:**
   ```bash
   pip install -r requirements.txt
   ```

That's it — no database to set up, no environment variables to configure.

---

## 4. Running the Application

Start the development server:

```bash
python3 app.py
```

You should see output like:

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

The API is now available at `http://127.0.0.1:5000`. A `courses.json` file
will appear in the project folder automatically — you don't need to create it
yourself.

To stop the server, press `Ctrl+C` in the terminal.

> **Port 5000 already in use?** See [Troubleshooting](#7-troubleshooting) below —
> this is a very common issue on macOS.

---

## 5. API Endpoints

Base URL: `http://127.0.0.1:5000`

All request and response bodies are JSON. When sending data (`POST`/`PUT`),
include the header `Content-Type: application/json`.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/courses` | Create a new course |
| `GET` | `/api/courses` | Get all courses |
| `GET` | `/api/courses/<id>` | Get one course by id |
| `PUT` | `/api/courses/<id>` | Update a course (any subset of fields) |
| `DELETE` | `/api/courses/<id>` | Delete a course |

### Create a course — `POST /api/courses`

Required fields: `name`, `description`, `target_date` (`YYYY-MM-DD`), `status`
(`"Not Started"`, `"In Progress"`, or `"Completed"`).

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-09-01",
    "status": "In Progress"
  }'
```

Response — `201 Created`:
```json
{
  "id": 1,
  "name": "Learn Flask",
  "description": "Build REST APIs with Flask",
  "target_date": "2026-09-01",
  "status": "In Progress",
  "created_at": "2026-07-05T12:48:01.844432Z"
}
```

### Get all courses — `GET /api/courses`

```bash
curl http://127.0.0.1:5000/api/courses
```

Response — `200 OK`: a JSON array of course objects (see above).

### Get one course — `GET /api/courses/<id>`

```bash
curl http://127.0.0.1:5000/api/courses/1
```

Response — `200 OK`: a single course object, or `404` if the id doesn't exist.

### Update a course — `PUT /api/courses/<id>`

Send only the fields you want to change — everything else stays the same.

```bash
curl -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completed"}'
```

Response — `200 OK`: the updated course object.

### Delete a course — `DELETE /api/courses/<id>`

```bash
curl -X DELETE http://127.0.0.1:5000/api/courses/1
```

Response — `200 OK`:
```json
{"message": "Course with id 1 deleted."}
```

For a full set of examples (including every error case), see
[`TESTING.md`](TESTING.md).

---

## 6. Testing

### Option A: Run the smoke-test script

With the server running in one terminal, open a second terminal and run:

```bash
./test_api.sh
```

This exercises every endpoint (create, list, get, update, delete) plus common
error cases (missing fields, invalid status, invalid date, not-found), and
prints each response so you can compare it against what's expected.

If you get a "permission denied" error, make the script executable first:
```bash
chmod +x test_api.sh
```

### Option B: Copy-paste individual curl commands

Open [`TESTING.md`](TESTING.md) for a complete, annotated list of curl
commands and their expected responses — useful when you want to test one
endpoint at a time and understand exactly what's happening.

### Option C: Use a GUI tool

If you prefer a visual interface over the terminal, tools like
[Postman](https://www.postman.com/) or [Insomnia](https://insomnia.rest/)
let you build and send the same requests with a form instead of curl.

---

## 7. Troubleshooting

**"Address already in use" / port 5000 error**
On macOS, the built-in AirPlay Receiver often uses port 5000. Either:
- Disable it: System Settings → General → AirDrop & Handoff → turn off
  "AirPlay Receiver", or
- Run the app on a different port:
  ```bash
  python3 -c "import app; app.init_courses_file(); app.app.run(port=5050)"
  ```
  and use `http://127.0.0.1:5050` in your requests instead.

**`ModuleNotFoundError: No module named 'flask'`**
Flask isn't installed in the Python environment you're using. Make sure your
virtual environment is activated (you should see `(venv)` in your prompt),
then run `pip install -r requirements.txt` again.

**`curl: command not found` (Windows)**
Recent versions of Windows 10/11 include curl by default. If it's missing,
use Git Bash, WSL, or a tool like Postman instead.

**Getting a `400 Bad Request` with a validation error**
Check that: all required fields are present, `status` is spelled exactly as
`"Not Started"`, `"In Progress"`, or `"Completed"`, and `target_date` is in
`YYYY-MM-DD` format (e.g. `2026-09-01`, not `09/01/2026`).

**Getting a `404 Not Found` for a course you just created**
Course ids are assigned in order starting from 1 and are based on what's
currently in `courses.json`. Run `GET /api/courses` to see the actual ids
in use — don't assume an id without checking.

**My changes aren't showing up / data looks wrong**
Open `courses.json` directly in a text editor to inspect its current
contents. Since it's just JSON, you can also manually edit or clear it
(e.g. set its contents to `[]`) while the server is stopped.

**Server won't stop with Ctrl+C**
Try `Ctrl+C` again, or close the terminal tab/window. On the next
`python3 app.py`, the server will pick up wherever `courses.json` left off.

---

## 8. Project Structure

```
codecrafthub/
├── app.py            # The Flask application: routes, validation, and JSON file storage
├── courses.json      # Auto-created on first run — this is where your course data lives
├── requirements.txt  # Python dependencies (just Flask)
├── test_api.sh       # Executable script that runs through every endpoint and error case
├── TESTING.md         # Detailed curl commands + expected responses for manual testing
└── README.md          # This file
```

### Why this structure?

- **`app.py`** contains everything needed to run the API in one file, which
  makes it easy to read top-to-bottom as a beginner: configuration, storage
  helpers (`load_courses`/`save_courses`), validation helpers, and finally
  the routes themselves.
- **`courses.json`** is not committed to version control in a real project
  (it's generated data, not source code) — but here it's left visible so you
  can inspect exactly what the API is storing after each request.
- **No `models/`, `services/`, or `templates/` folders** — those patterns
  matter once an app grows large enough to need them. For a project this
  size, splitting things up prematurely would make it harder to follow, not
  easier.

---

## What's Next?

Once you're comfortable with this project, consider extending it to
practice more REST API concepts:
- Add query-string filtering, e.g. `GET /api/courses?status=In+Progress`
- Add sorting, e.g. `GET /api/courses?sort=target_date`
- Add pagination for large course lists
- Swap the JSON file for a real database (SQLite is a natural next step)