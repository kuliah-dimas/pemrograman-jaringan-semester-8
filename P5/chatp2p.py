import socket
import threading
import sys

def handle_receive(conn):
    """Fungsi untuk terus-menerus menerima pesan dari peer."""
    while True:
        try:
            message = conn.recv(1024).decode('utf-8')
            if not message:
                print("\n[Sistem] Koneksi terputus.")
                break
            print(f"\n[Pesan masuk]: {message}")
            print("Ketik pesan: ", end="", flush=True)
        except:
            break
    conn.close()
    sys.exit()

def start_p2p():
    print("=== P2P CHAT ===")
    print("1. Jadi Server")
    print("2. Jadi Client")
    pilihan = input("Pilih: ")

    conn = None

    if pilihan == '1':
        # Logika Server
        port = int(input("Masukkan port: "))
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('0.0.0.0', port))
        server.listen(1)
        print(f"Menunggu koneksi di port {port}...")
        
        conn, addr = server.accept()
        print(f"Terhubung dengan: {addr}")

    elif pilihan == '2':
        # Logika Client
        ip_server = input("Masukkan IP server: ")
        port = int(input("Masukkan port: "))
        conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            conn.connect((ip_server, port))
            print("Terhubung ke peer!")
        except Exception as e:
            print(f"Gagal terhubung: {e}")
            return
    else:
        print("Pilihan tidak valid.")
        return

    # Menjalankan thread untuk menerima pesan agar bisa mengetik sambil menerima
    threading.Thread(target=handle_receive, args=(conn,), daemon=True).start()

    # Loop utama untuk mengirim pesan
    while True:
        try:
            msg = input("Ketik pesan: ")
            if msg.lower() == 'exit':
                break
            conn.send(msg.encode('utf-8'))
        except KeyboardInterrupt:
            break

    conn.close()

if __name__ == "__main__":
    start_p2p()