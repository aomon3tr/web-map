"""作った地図をローカルで開く。既定は http://127.0.0.1:8765/ 。使用中なら次の空きポートを使う。"""

from __future__ import annotations

import argparse
import functools
import http.server
import socket
import socketserver
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
PORT_TRIES = 20


def choose_port(preferred: int) -> int:
    for port in range(preferred, preferred + PORT_TRIES):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((HOST, port))
            except OSError:
                continue
            return port
    raise SystemExit(
        f"{HOST}:{preferred} から {PORT_TRIES} 個のポートはすべて使用中です。"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="地図をブラウザで開きます。")
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"試し始めるポート。既定は {DEFAULT_PORT}。",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="ブラウザを自動で開かない。",
    )
    args = parser.parse_args()

    port = choose_port(args.port)
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(ROOT),
    )
    httpd = socketserver.TCPServer((HOST, port), handler)

    url = f"http://{HOST}:{port}/"
    print(f"地図を配信しています: {url}", flush=True)
    print("止めるときは Ctrl+C", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        with httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n停止しました。")


if __name__ == "__main__":
    main()
