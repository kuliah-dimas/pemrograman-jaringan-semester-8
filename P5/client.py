import socket
import os

# --- PENGATURAN IP ---
# Ganti "localhost" dengan IP temen kamu (misal: "192.168.1.10")
SERVER = "172.20.10.4" 
PORT = 5050
# ---------------------

ADDR = (SERVER, PORT)
SEPARATOR = "<SEPARATOR>"
CHUNKSIZE = 4 * 1024

def send_file(conn, filename):
    if not os.path.exists(filename):
        print(f"[ERROR] File {filename} tidak ada.")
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
    if not data or SEPARATOR not in data:
        print("[ERROR] Data metadata tidak valid atau koneksi terputus.")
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

def upload_file_to_server(filename):
    """Mengirim file dari Client ke Server"""
    print(f"[STARTING] Mencoba mengirim {filename} ke {SERVER}...")
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(10) # Maksimal nunggu 10 detik
        client.connect(ADDR)

        client.send("UPLOAD".encode())
        response = client.recv(1024).decode()

        if response == "OK":
            send_file(client, filename)
        
        client.close()
    except Exception as e:
        print(f"[ERROR] Gagal menyambung: {e}")

def download_file_from_server(filename):
    """Mengambil file dari Server ke Client"""
    print(f"[STARTING] Mencoba mengambil {filename} dari {SERVER}...")
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(10) # Maksimal nunggu 10 detik
        client.connect(ADDR)

        client.send("DOWNLOAD".encode())
        response = client.recv(1024).decode()

        if response == "OK":
            client.send(filename.encode())
            receive_file(client)

        client.close()
    except Exception as e:
        print(f"[ERROR] Gagal menyambung: {e}")

if __name__ == '__main__':
    # Pastikan file ini ada sebelum dijalankan
    filename_target = "file.txt"
    
    if not os.path.exists(filename_target):
        # Buat file contoh kalau belum ada
        with open(filename_target, "w") as f:
            f.write("Halo ini isi file testing!")
        print(f"[INFO] File {filename_target} dibuat otomatis untuk testing.")

    # Contoh: Kirim file ke temen
    upload_file_to_server(filename_target)
    
    # Contoh: Ambil file dari temen (teman harus punya file ini di foldernya)
    # download_file_from_server("file_dari_temen.txt")