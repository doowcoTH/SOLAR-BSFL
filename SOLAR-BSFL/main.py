import http.server
import socketserver
import webbrowser
import threading
import os

PORT = 8000

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_FOLDER = os.path.join(BASE_DIR, "web")


class ServerHandler(http.server.SimpleHTTPRequestHandler):
    pass


if __name__ == "__main__":

    if not os.path.exists(WEB_FOLDER):
        print("ERROR: web folder not found!")
        exit()

    os.chdir(WEB_FOLDER)

    socketserver.TCPServer.allow_reuse_address = True

    server = socketserver.TCPServer(
        ("127.0.0.1", PORT),
        ServerHandler
    )

    URL = f"http://127.0.0.1:{PORT}"

    print("=" * 50)
    print("       SOLAR-BSFL WEB SYSTEM")
    print("=" * 50)
    print(f"Server: {URL}")
    print("Status: ONLINE")
    print("Press CTRL+C to stop")
    print("=" * 50)

    threading.Timer(
        1.0,
        lambda: webbrowser.open(URL)
    ).start()

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nSOLAR-BSFL shutting down...")

    finally:
        server.server_close()