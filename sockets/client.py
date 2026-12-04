"""[A] Connects to server.py, sends a message, prints the reply.

Run:   python client.py <server_ip> [message]
"""
import socket
import sys

if len(sys.argv) < 2:
    print("Usage: python client.py <server_ip> [message]")
    sys.exit(1)

ip = sys.argv[1]
msg = sys.argv[2] if len(sys.argv) > 2 else "hello"

c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    c.connect((ip, 9000))
except ConnectionRefusedError:
    print("Connection refused")
    sys.exit(1)
print("Connected from my side:", c.getsockname())     # my IP and port
c.sendall(msg.encode())
print("Server says:", c.recv(1024).decode())
c.close()
