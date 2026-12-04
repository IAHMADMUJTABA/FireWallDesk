import socket
import sys
port = 9000
if len(sys.argv) > 1:
    host = sys.argv[1]
else:
    host = "0.0.0.0"

def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()
server_ip = get_lan_ip()
srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((host, port))
srv.listen()
print(f"Server listening on {host} : {port} (my LAN IP: {server_ip})")
while True:
    conn, addr = srv.accept()
    client_ip, client_port = addr
    print(f"Client connected: {client_ip}:{client_port}")
    data = conn.recv(1024)
    print("Message:", data.decode(errors="replace"))
    if client_ip == "127.0.0.1" or client_ip == server_ip:
        reply = "LOCAL"
    else:
        reply = "REMOTE"
    conn.sendall(reply.encode())
    print("replied : ", reply)
    conn.close()