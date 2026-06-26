import socket
import threading
import os

PORT = 5050
# Gunakan "0.0.0.0" agar server bisa menerima koneksi dari IP mana saja dalam jaringan
SERVER = "0.0.0.0" 
ADDR = (SERVER, PORT)
SEPARATOR = "<SEPARATOR>"
CHUNKSIZE = 4 * 1024

def send_file(conn, filename):
    if not os.path.exists(filename):
        print(f"[ERROR] File {filename} tidak ditemukan.")
        return

    filesize = os.path.getsize(filename)
    conn.send(f"{filename}{SEPARATOR}{filesize}".encode())

    with open(filename, "rb") as f:
        while True:
            bytes_read = f.read(CHUNKSIZE)
            if not bytes_read:
                break
            conn.sendall(bytes_read)
    print(f"[SENT] File {filename} berhasil dikirim.")

def receive_file(conn):
    data = conn.recv(1024).decode()
    if not data:
        return
    
    filename, filesize = data.split(SEPARATOR)
    filename = os.path.basename(filename)
    filesize = int(filesize)

    with open(f"received_{filename}", "wb") as f:
        remaining = filesize
        while remaining > 0:
            bytes_to_read = min(remaining, CHUNKSIZE)
            bytes_read = conn.recv(bytes_to_read)
            if not bytes_read:
                break
            f.write(bytes_read)
            remaining -= len(bytes_read)
    print(f"[RECEIVED] File {filename} berhasil diterima.")

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")

    try:
        data = conn.recv(1024).decode()
        if data == "UPLOAD": # Client mau ngirim file ke Server
            conn.send("OK".encode())
            receive_file(conn)
        elif data == "DOWNLOAD": # Client mau minta file dari Server
            conn.send("OK".encode())
            filename = conn.recv(1024).decode()
            send_file(conn, filename)
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        conn.close()
        print(f"[DISCONNECTED] {addr} disconnected.")

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(ADDR)

    server.listen()
    
    # Cara lebih akurat mendapatkan IP lokal asli
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except:
        local_ip = socket.gethostbyname(socket.gethostname())

    print(f"[LISTENING] Server berjalan di {local_ip}:{PORT}")
    print(f"Kasih IP {local_ip} ini ke temen kamu!")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()
        print(f"[ACTIVE CONNECTIONS] {threading.activeCount() - 1}")

if __name__ == '__main__':
    start_server()