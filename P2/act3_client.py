import socket

# --- Konfigurasi ---
SERVER_IP = '127.0.0.1'
SERVER_PORT = 9001

def start_client():
    # Inisialisasi UDP Socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_socket.settimeout(5.0) # Timeout 5 detik

    print("--- DNS Client Interaktif (TTL & Cache) ---")
    print("Petunjuk:")
    print("- Ketik domain (misal: google.com) untuk resolusi")
    print("- Ketik 'SHOW CACHE' untuk melihat isi cache di server")
    print("- Ketik 'exit' untuk keluar\n")

    try:
        while True:
            # Input pengguna
            message = input("Masukkan domain: ").strip()

            if not message:
                continue

            if message.lower() == 'exit':
                print("Menutup client...")
                break

            try:
                # Mengirim request ke server
                client_socket.sendto(message.encode('utf-8'), (SERVER_IP, SERVER_PORT))

                # Menerima respon dari server
                data, _ = client_socket.recvfrom(4096) # Buffer besar untuk SHOW CACHE
                response = data.decode('utf-8')

                # Menampilkan output
                print(f"Server: {response}\n")

            except socket.timeout:
                print("Error: Server tidak merespon (Timeout).\n")
            except Exception as e:
                print(f"Terjadi kesalahan: {e}\n")

    except KeyboardInterrupt:
        print("\nSesi dihentikan.")
    finally:
        client_socket.close()

if __name__ == "__main__":
    start_client()