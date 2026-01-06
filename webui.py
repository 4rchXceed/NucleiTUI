from textual_serve.server import Server
import sys

if len(sys.argv) < 2:
    print("Usage: python webui.py <port> [python-executable]")
    sys.exit(1)

if len(sys.argv) == 3:
    python_executable = sys.argv[2]
    server = Server(f"{python_executable} main.py", port=int(sys.argv[1]))
else:
    server = Server("python3 main.py", port=int(sys.argv[1]))

server.serve()
