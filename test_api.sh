#!/bin/bash
# Quick smoke test for the CodeCraftHub API.
# Usage: start the server first (python3 app.py), then run ./test_api.sh
BASE_URL="http://127.0.0.1:5000"

echo "=== POST: create course ==="
curl -s -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"Learn Flask","description":"Build REST APIs","target_date":"2026-09-01","status":"In Progress"}'
echo -e "\n"

echo "=== POST: missing fields (expect 400) ==="
curl -s -w " [%{http_code}]" -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"Incomplete"}'
echo -e "\n"

echo "=== POST: invalid status (expect 400) ==="
curl -s -w " [%{http_code}]" -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"X","description":"Y","target_date":"2026-09-01","status":"Almost Done"}'
echo -e "\n"

echo "=== POST: invalid date format (expect 400) ==="
curl -s -w " [%{http_code}]" -X POST "$BASE_URL/api/courses" -H "Content-Type: application/json" \
  -d '{"name":"X","description":"Y","target_date":"09-01-2026","status":"Not Started"}'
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

echo "=== PUT: not found (expect 404) ==="
curl -s -w " [%{http_code}]" -X PUT "$BASE_URL/api/courses/99" -H "Content-Type: application/json" \
  -d '{"status":"Completed"}'
echo -e "\n"

echo "=== DELETE: remove course ==="
curl -s -X DELETE "$BASE_URL/api/courses/1"
echo -e "\n"

echo "=== DELETE: not found (expect 404) ==="
curl -s -w " [%{http_code}]" -X DELETE "$BASE_URL/api/courses/1"
echo -e "\n"

echo "=== GET: all courses after delete ==="
curl -s "$BASE_URL/api/courses"
echo -e "\n"
