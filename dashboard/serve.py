from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print('Open http://127.0.0.1:8080 in Chrome')
ThreadingHTTPServer(('127.0.0.1',8080), SimpleHTTPRequestHandler).serve_forever()
