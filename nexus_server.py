import json
import time
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

users = {}      
messages = []   

class NexusServer(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass 

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            self._send_json({"error": "Invalid JSON"}, 400)
            return

        if self.path == '/register':
            username, password = data.get('username'), data.get('password')
            if not username or not password:
                self._send_json({"error": "Empty fields"}, 400)
            elif username in users:
                self._send_json({"error": "User exists"}, 400)
            else:
                users[username] = password
                self._send_json({"status": "ok"})

        elif self.path == '/login':
            username, password = data.get('username'), data.get('password')
            if users.get(username) == password:
                self._send_json({"status": "ok"})
            else:
                self._send_json({"error": "Wrong login or password"}, 401)

        elif self.path == '/send':
            sender, receiver, text = data.get('from'), data.get('to'), data.get('text')
            if not sender or not receiver or not text:
                self._send_json({"error": "Empty fields"}, 400)
            else:
                current_time = time.strftime("%H:%M")
                messages.append({"from": sender, "to": receiver, "text": text, "time": current_time})
                self._send_json({"status": "ok"})

    def do_GET(self):
        if self.path == '/users':
            self._send_json(list(users.keys()))
            return
            
        if self.path.startswith('/messages'):
            query = self.path.split('?')[1] if '?' in self.path else ''
            params = dict(q.split('=') for q in query.split('&') if '=' in q)
            user1, user2 = params.get('user1'), params.get('user2')

            if not user1 or not user2:
                self._send_json({"error": "Missing users"}, 400)
                return

            chat = [m for m in messages if (m['from'] == user1 and m['to'] == user2) or (m['from'] == user2 and m['to'] == user1)]
            self._send_json(chat)
            return

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    print(f"Nexus Server запущен на порту {port}...")
    HTTPServer(('0.0.0.0', port), NexusServer).serve_forever()
