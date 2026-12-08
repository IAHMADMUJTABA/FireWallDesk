import socket
import sys
if len(sys.argv) < 2:
    print("missing server ip")
    sys.exit(1)
ip = sys.argv[1]
port = 9000
if len(sys.argv) > 2:
    msg = sys.argv[2]
else:
    msg = "hello"
clnt = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    clnt.connect((ip, port))
except ConnectionRefusedError:
    print("connection refused")
    sys.exit(1)
print("my side", clnt.getsockname())
clnt.sendall(msg.encode())
ans = clnt.recv(1024).decode()
print("server reply", ans)
clnt.close()