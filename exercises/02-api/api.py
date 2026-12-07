from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from application import dispatch


class ApiHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        status, headers, body = dispatch(self.path, self.headers, self.rfile)
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    address = ("127.0.0.1", 8000)
    with ThreadingHTTPServer(address, ApiHandler) as server:
        print(f"Listening on http://{address[0]}:{address[1]}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
