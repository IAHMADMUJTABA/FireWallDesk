"""[A] TCP server on port 9000: prints who connected and replies LOCAL or REMOTE.

Run:   python server.py 127.0.0.1      (test 1 and 2)
       python server.py 0.0.0.0        (test 3 and 4)
"""
import socket
import sys

PORT = 9000
host = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"


def my_lan_ip():
    """This laptop's own LAN IP (no data is really sent; we only read our own address)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


server_ip = my_lan_ip()

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)     # IPv4 + TCP
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)   # allow quick restart
srv.bind((host, PORT))                                      # give the socket an address
srv.listen()                                                # listening socket
print(f"Server listening on {host}:{PORT}  (my LAN IP: {server_ip})")

while True:
    conn, addr = srv.accept()            # waits; returns a NEW connected socket
    client_ip, client_port = addr
    print(f"Client connected: {client_ip}:{client_port}")
    data = conn.recv(1024)
    print("Message:", data.decode(errors="replace"))
    reply = "LOCAL" if client_ip in ("127.0.0.1", server_ip) else "REMOTE"
    conn.sendall(reply.encode())
    print("Replied:", reply)
    conn.close()
