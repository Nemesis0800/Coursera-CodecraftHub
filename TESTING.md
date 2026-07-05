# Testing the CodeCraftHub API

Start the server first:

```bash
cd codecrafthub
python3 app.py
```

> Note: If port 5000 is already taken (common on macOS due to AirPlay Receiver),
> either disable AirPlay Receiver in System Settings, or run on another port:
> `python3 -c "import app; app.init_courses_file(); app.app.run(port=5050)"`
> and swap `5000` for `5050` in every command below.

All commands assume the base URL `http://127.0.0.1:5000`. Run them in order —
some depend on data created by earlier ones (e.g. course `id: 1` must exist
before you can GET/PUT/DELETE it).

---

## 1. POST /api/courses — Create a course

### 1a. Successful creation

```bash
curl -s -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-09-01",
    "status": "In Progress"
  }'
```

**Expected response** — `201 Created`:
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

### 1b. A couple more sample courses (to have data for GET-all)

```bash
curl -s -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Learn Docker",
    "description": "Containerize apps for deployment",
    "target_date": "2026-10-15",
    "status": "Not Started"
  }'
```

```bash
curl -s -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Master SQL",
    "description": "Advanced queries and indexing",
    "target_date": "2026-08-20",
    "status": "Completed"
  }'
```

### 1c. Error — missing required fields

```bash
curl -s -w "\nStatus: %{http_code}\n" -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Incomplete Course"}'
```

**Expected response** — `400 Bad Request`:
```json
{
  "error": "Validation failed",
  "details": ["Missing required field(s): description, target_date, status"]
}
```

### 1d. Error — invalid status value

```bash
curl -s -w "\nStatus: %{http_code}\n" -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bad Status Course",
    "description": "Testing invalid status",
    "target_date": "2026-09-01",
    "status": "Almost Done"
  }'
```

**Expected response** — `400 Bad Request`:
```json
{
  "error": "Validation failed",
  "details": ["Field 'status' must be one of: Not Started, In Progress, Completed"]
}
```

### 1e. Error — invalid date format

```bash
curl -s -w "\nStatus: %{http_code}\n" -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bad Date Course",
    "description": "Testing invalid date",
    "target_date": "09-01-2026",
    "status": "Not Started"
  }'
```

**Expected response** — `400 Bad Request`:
```json
{
  "error": "Validation failed",
  "details": ["Field 'target_date' must be in YYYY-MM-DD format."]
}
```

### 1f. Error — empty/invalid JSON body

```bash
curl -s -w "\nStatus: %{http_code}\n" -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d 'not valid json'
```

**Expected response** — `400 Bad Request`:
```json
{"error": "Request body must be valid JSON."}
```

---

## 2. GET /api/courses — List all courses

```bash
curl -s http://127.0.0.1:5000/api/courses
```

**Expected response** — `200 OK`:
```json
[
  {
    "id": 1,
    "name": "Learn Flask",
    "description": "Build REST APIs with Flask",
    "target_date": "2026-09-01",
    "status": "In Progress",
    "created_at": "2026-07-05T12:48:01.844432Z"
  },
  {
    "id": 2,
    "name": "Learn Docker",
    "description": "Containerize apps for deployment",
    "target_date": "2026-10-15",
    "status": "Not Started",
    "created_at": "2026-07-05T12:48:05.912345Z"
  },
  {
    "id": 3,
    "name": "Master SQL",
    "description": "Advanced queries and indexing",
    "target_date": "2026-08-20",
    "status": "Completed",
    "created_at": "2026-07-05T12:48:07.203456Z"
  }
]
```

---

## 3. GET /api/courses/\<id\> — Get a single course

### 3a. Successful lookup

```bash
curl -s http://127.0.0.1:5000/api/courses/1
```

**Expected response** — `200 OK`:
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

### 3b. Error — course not found

```bash
curl -s -w "\nStatus: %{http_code}\n" http://127.0.0.1:5000/api/courses/99
```

**Expected response** — `404 Not Found`:
```json
{"error": "Course with id 99 not found."}
```

---

## 4. PUT /api/courses/\<id\> — Update a course

### 4a. Successful partial update (just change status)

```bash
curl -s -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completed"}'
```

**Expected response** — `200 OK`:
```json
{
  "id": 1,
  "name": "Learn Flask",
  "description": "Build REST APIs with Flask",
  "target_date": "2026-09-01",
  "status": "Completed",
  "created_at": "2026-07-05T12:48:01.844432Z"
}
```

### 4b. Successful full update (all fields)

```bash
curl -s -X PUT http://127.0.0.1:5000/api/courses/2 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Learn Docker & Kubernetes",
    "description": "Containerize and orchestrate apps",
    "target_date": "2026-11-01",
    "status": "In Progress"
  }'
```

**Expected response** — `200 OK` (same fields, updated values, `id` and `created_at` unchanged).

### 4c. Error — invalid status on update

```bash
curl -s -w "\nStatus: %{http_code}\n" -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Halfway"}'
```

**Expected response** — `400 Bad Request`:
```json
{
  "error": "Validation failed",
  "details": ["Field 'status' must be one of: Not Started, In Progress, Completed"]
}
```

### 4d. Error — course not found

```bash
curl -s -w "\nStatus: %{http_code}\n" -X PUT http://127.0.0.1:5000/api/courses/99 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completed"}'
```

**Expected response** — `404 Not Found`:
```json
{"error": "Course with id 99 not found."}
```

---

## 5. DELETE /api/courses/\<id\> — Delete a course

### 5a. Successful deletion

```bash
curl -s -X DELETE http://127.0.0.1:5000/api/courses/3
```

**Expected response** — `200 OK`:
```json
{"message": "Course with id 3 deleted."}
```

### 5b. Error — course not found (delete the same id again)

```bash
curl -s -w "\nStatus: %{http_code}\n" -X DELETE http://127.0.0.1:5000/api/courses/3
```

**Expected response** — `404 Not Found`:
```json
{"error": "Course with id 3 not found."}
```

---

## 6. Extra error scenarios

### 6a. Unknown route

```bash
curl -s -w "\nStatus: %{http_code}\n" http://127.0.0.1:5000/api/nonexistent
```

**Expected response** — `404 Not Found`:
```json
{"error": "The requested endpoint does not exist."}
```

### 6b. Wrong HTTP method on a valid route

```bash
curl -s -w "\nStatus: %{http_code}\n" -X PATCH http://127.0.0.1:5000/api/courses/1
```

**Expected response** — `405 Method Not Allowed`:
```json
{"error": "This HTTP method is not allowed for this endpoint."}
```

---

## Full smoke-test script

Save this as `test_api.sh`, `chmod +x test_api.sh`, then run `./test_api.sh`
(server must already be running):

```bash
#!/bin/bash
BASE_URL="http://127.0.0.1:5000"

echo "=== POST: create course ==="
curl -s -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"Learn Flask","description":"Build REST APIs","target_date":"2026-09-01","status":"In Progress"}'
echo -e "\n"

echo "=== POST: missing fields (expect 400) ==="
curl -s -w " [%{http_code}]" -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"Incomplete"}'
echo -e "\n"

echo "=== GET: all courses ==="
curl -s "$BASE_URL/api/courses"
echo -e "\n"

echo "=== GET: single course ==="
curl -s "$BASE_URL/api/courses/1"
echo -e "\n"

echo "=== GET: not found (expect 404) ==="
curl -s -w " [%{http_code}]" "$BASE_URL/api/courses/99"
echo -e "\n"

echo "=== PUT: update status ==="
curl -s -X PUT "$BASE_URL/api/courses/1" -H "Content-Type: application/json" \
  -d '{"status":"Completed"}'
echo -e "\n"

echo "=== DELETE: remove course ==="
curl -s -X DELETE "$BASE_URL/api/courses/1"
echo -e "\n"

echo "=== GET: all courses after delete ==="
curl -s "$BASE_URL/api/courses"
echo -e "\n"
```