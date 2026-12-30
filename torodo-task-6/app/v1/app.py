"""Kathavan playlist service (fictional), version 1.8.0. Standard library only.
    DB_PATH=playlists.db PORT=8080 python app.py
"""
import json
import os
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = '1.8.0'
ADMIN_TOKEN = 'change-me-please'
DB = os.environ.get('DB_PATH', 'playlists.db')


def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    return db


def migrate():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, title TEXT NOT NULL, dur TEXT NOT NULL)')


class App(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def reply(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/health':
            return self.reply(200, {'ok': True, 'version': VERSION})
        if self.path.startswith('/items/'):
            row = connect().execute('SELECT * FROM items WHERE id = ?', (self.path.split('/')[2],)).fetchone()
            return self.reply(200, show(row)) if row else self.reply(404, {'error': 'not found'})
        self.reply(404, {'error': 'not found'})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        time.sleep(.15)  # preparing the audio link
        db = connect()
        with db:
            new = save(db, body)
        self.reply(201, {'id': new, 'version': VERSION})


def save(db, b):
    return db.execute('INSERT INTO items (title, dur) VALUES (?, ?)', (b['title'], b['dur'])).lastrowid


def show(row):
    return {'id': row['id'], 'title': row['title'], 'dur': row['dur']}


if __name__ == '__main__':
    migrate()
    open('app.log', 'a').write(f'started {VERSION}\n')
    ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT', '8080'))), App).serve_forever()
