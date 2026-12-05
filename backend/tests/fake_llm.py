import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); m = b["messages"]; last = m[-1]
        users = " ".join(x["content"].lower() for x in m if x["role"] == "user" and x.get("content"))
        def call(n, a): return {"role": "assistant", "content": None, "tool_calls": [{"id": "c1", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}}]}
        if "loop" in users: msg = call("get_profile", {})
        elif last["role"] == "tool": msg = {"role": "assistant", "content": "Done. " + last["content"][:60]}
        elif "remote job" in users: msg = call("search_jobs", {"mode": "remote"})
        elif "i know" in users: msg = call("add_skills", {"skills": ["Python", "SQL"]})
        elif "apply" in users: msg = call("apply_to_job", {"job_id": 1})
        else: msg = {"role": "assistant", "content": "Hello"}
        out = json.dumps({"choices": [{"message": msg}]}).encode(); s.send_response(200); s.send_header("Content-Type", "application/json"); s.send_header("Content-Length", str(len(out))); s.end_headers(); s.wfile.write(out)
    def log_message(*a): pass
def start():
    srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv
