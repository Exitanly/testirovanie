"""REST API сервиса заметок (учебный, только стандартная библиотека).

Спецификация: docs/TZ_v5_notes_api.md и docs/openapi.yaml
Запуск:  python -m src.v5_notes_api.notes_api   (порт 8000)
"""
import json
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

NOTES = {}
NEXT_ID = [1]


def reset():
    NOTES.clear()
    NEXT_ID[0] = 1


class NotesHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body=None):
        data = b""
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if data:
            self.wfile.write(data)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        try:
            if self.path == "/notes":
                self._send(200, list(NOTES.values()))
            elif re.match(r"^/notes/(\d+)$", self.path):
                nid = int(re.match(r"^/notes/(\d+)$", self.path).group(1))
                self._send(200, NOTES[nid])
            else:
                self._send(404, {"error": "Not found"})
        except Exception as e:
            self._send(500, {"error": str(e)})

    def do_POST(self):
        try:
            if self.path != "/notes":
                self._send(404, {"error": "Not found"})
                return
            body = self._read_json()
            title = body.get("title")
            text = body.get("text", "")
            nid = NEXT_ID[0]
            NEXT_ID[0] += 1
            note = {"id": nid, "title": title, "text": text, "created_at": datetime.now().isoformat()}
            NOTES[nid] = note
            self._send(200, note)
        except Exception as e:
            self._send(500, {"error": str(e)})

    def do_PUT(self):
        try:
            m = re.match(r"^/notes/(\d+)$", self.path)
            if not m:
                self._send(404, {"error": "Not found"})
                return
            nid = int(m.group(1))
            body = self._read_json()
            note = NOTES.get(nid)
            if note is None:
                note = {"id": nid, "title": "", "text": "", "created_at": datetime.now().isoformat()}
                NOTES[nid] = note
            note["title"] = body.get("title", note["title"])
            note["text"] = body.get("text", note["text"])
            self._send(200, note)
        except Exception as e:
            self._send(500, {"error": str(e)})

    def do_DELETE(self):
        try:
            m = re.match(r"^/notes/(\d+)$", self.path)
            if not m:
                self._send(404, {"error": "Not found"})
                return
            nid = int(m.group(1))
            NOTES.pop(nid, None)
            self._send(200, {"deleted": True})
        except Exception as e:
            self._send(500, {"error": str(e)})


def create_server(host="127.0.0.1", port=8000):
    return HTTPServer((host, port), NotesHandler)


if __name__ == "__main__":
    srv = create_server()
    print("Notes API: http://127.0.0.1:8000/notes  (Ctrl+C для остановки)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.server_close()
