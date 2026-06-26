import socket

def start_client(server_host='127.0.0.1', server_port=50053):
    """
    Menjalankan client DNS berbasis UDP secara interaktif.
    """
    # Menggunakan UDP (SOCK_DGRAM)
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Opsional: Set timeout agar client tidak menunggu selamanya jika server mati
    client_socket.settimeout(30.0)
    
    print("--- Simulasi Client DNS (UDP) ---")
    print("Ketik 'exit' atau 'keluar' untuk menghentikan program.\n")
    
    try:
        while True:
            # Input interaktif dari pengguna
            domain = input("Masukkan domain: ").strip()
            
            # Cek perintah keluar
            if domain.lower() in ['exit', 'keluar']:
                print("Menutup client...")
                break
            
            if not domain:
                continue
            
            try:
                # Mengirim request ke server
                client_socket.sendto(domain.encode('utf-8'), (server_host, server_port))
                
                # Menunggu respon dari server
                data, server_address = client_socket.recvfrom(1024)
                ip_address = data.decode('utf-8')
                
                # Menampilkan hasil dalam format yang diminta
                print(f"Server: {domain} → {ip_address}\n")
                
            except socket.timeout:
                print("[Error] Server tidak merespon (Timeout).\n")
            except Exception as e:
                print(f"[Error] Terjadi kesalahan: {e}\n")
                
    except KeyboardInterrupt:
        print("\nSesi dihentikan oleh user.")
    finally:
        client_socket.close()

if __name__ == "__main__":
    start_client()