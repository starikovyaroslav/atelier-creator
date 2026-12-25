#!/usr/bin/env python3
'''Private test-only same-origin static server. Switching roots simulates deployment upgrade;
never reads/writes browser localStorage or game state. No external network.'''
import argparse,http.server,pathlib
p=argparse.ArgumentParser();p.add_argument('--port',type=int,required=True);p.add_argument('--root-file',type=pathlib.Path,required=True);a=p.parse_args()
class Handler(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  self.directory=str(pathlib.Path(a.root_file.read_text().strip()).resolve());super().do_GET()
 def do_HEAD(self):
  self.directory=str(pathlib.Path(a.root_file.read_text().strip()).resolve());super().do_HEAD()
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
