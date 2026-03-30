#!/usr/bin/env python3

import os
from http.server import HTTPServer, BaseHTTPRequestHandler

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class SimpleUploadHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_type = self.headers.get("Content-Type")
        if not content_type or "multipart/form-data" not in content_type:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Expected multipart/form-data")
            return

        boundary = content_type.split("boundary=")[-1].encode()
        content_length = int(self.headers.get("Content-Length"))
        body = self.rfile.read(content_length)

        parts = body.split(b"--" + boundary)

        saved_files = []

        for part in parts:
            if b"Content-Disposition" not in part:
                continue

            headers, file_data = part.split(b"\r\n\r\n", 1)
            file_data = file_data.rstrip(b"\r\n--")

            header_lines = headers.decode(errors="ignore").split("\r\n")
            for line in header_lines:
                if "filename=" in line:
                    filename = line.split("filename=")[-1].strip('"')
                    filename = os.path.basename(filename)  # prevent path traversal
                    filepath = os.path.join(UPLOAD_DIR, filename)

                    with open(filepath, "wb") as f:
                        f.write(file_data)

                    saved_files.append(filename)

        self.send_response(200)
        self.end_headers()
        response = f"Saved files: {', '.join(saved_files)}"
        self.wfile.write(response.encode())


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), SimpleUploadHandler)
    print("Server running on http://0.0.0.0:8000")
    server.serve_forever()