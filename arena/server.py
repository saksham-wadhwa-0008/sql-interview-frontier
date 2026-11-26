"""Web Server backend serving the interactive SQL Arena interface and REST API."""
import json
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import sys
from pathlib import Path
from arena.config import WEB_DIR, DEFAULT_DB_PATH
from arena.problems.registry import get_all_problems, get_problem_by_id
from arena.runner import grade_problem, execute_query
from arena.db import get_connection

class ArenaRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/problems":
            problems = get_all_problems()
            data = [
                {
                    "id": p.id,
                    "title": p.title,
                    "track": p.track,
                    "difficulty": p.difficulty,
                    "category": p.category,
                    "tables": p.schema_tables
                }
                for p in problems
            ]
            self._send_json(data)
            return

        if path.startswith("/api/problems/"):
            prob_id = path.split("/api/problems/")[1]
            p = get_problem_by_id(prob_id)
            if not p:
                self._send_json({"error": "Problem not found"}, status=404)
                return
            data = {
                "id": p.id,
                "title": p.title,
                "track": p.track,
                "difficulty": p.difficulty,
                "category": p.category,
                "description": p.description,
                "schema_tables": p.schema_tables,
                "hints": p.hints,
                "starter_sql": p.starter_sql,
                "reference_sql": p.reference_sql,
                "bigquery_notes": p.bigquery_notes,
                "tsql_notes": p.tsql_notes,
                "analytical_breakdown": p.analytical_breakdown
            }
            self._send_json(data)
            return

        if path == "/api/schema":
            conn = get_connection(str(DEFAULT_DB_PATH), read_only=True)
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
                tables = [r[0] for r in cursor.fetchall() if not r[0].startswith("sqlite_")]
                schema_info = {}
                for tbl in tables:
                    cursor.execute(f'PRAGMA table_info("{tbl}");')
                    cols = [{"name": c[1], "type": c[2], "notnull": bool(c[3])} for c in cursor.fetchall()]
                    cursor.execute(f'SELECT COUNT(*) FROM "{tbl}";')
                    count = cursor.fetchone()[0]
                    schema_info[tbl] = {"columns": cols, "row_count": count}
                self._send_json(schema_info)
            finally:
                conn.close()
            return

        if path.startswith("/api/schema/"):
            table_name = path.split("/api/schema/")[1]
            conn = get_connection(str(DEFAULT_DB_PATH), read_only=True)
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                allowed_tables = {row[0] for row in cursor.fetchall()}
                if table_name not in allowed_tables:
                    self._send_json({"error": "Invalid or non-existent table name"}, status=400)
                    return

                cursor.execute(f'SELECT * FROM "{table_name}" LIMIT 10;')
                cols = [d[0] for d in cursor.description] if cursor.description else []
                rows = [list(r) for r in cursor.fetchall()]
                self._send_json({"table": table_name, "columns": cols, "rows": rows})
            except Exception as e:
                self._send_json({"error": str(e)}, status=400)
            finally:
                conn.close()
            return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body) if body else {}

        if path == "/api/test":
            prob_id = data.get("problem_id")
            query = data.get("query", "")
            p = get_problem_by_id(prob_id)
            if not p:
                self._send_json({"error": "Problem not found"}, status=404)
                return
            result = grade_problem(p, query)
            self._send_json(result)
            return

        if path == "/api/run_raw":
            query = data.get("query", "")
            conn = get_connection(str(DEFAULT_DB_PATH), read_only=True)
            try:
                res = execute_query(conn, query)
                self._send_json(res.to_dict())
            finally:
                conn.close()
            return

        self._send_json({"error": "Unknown endpoint"}, status=404)

def run_server(port: int = 8080):
    server = ThreadingHTTPServer(("0.0.0.0", port), ArenaRequestHandler)
    print(f"SQL Interview Frontier Server running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
