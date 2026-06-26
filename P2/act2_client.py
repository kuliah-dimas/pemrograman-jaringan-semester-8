import socket

def start_client(server_host='127.0.0.1', server_port=50053):
    """
    Menjalankan DNS Client berbasis UDP secara interaktif.
    """
    # Inisialisasi UDP Socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_socket.settimeout(5.0) # Timeout 5 detik
    
    print("--- DNS Client dengan Filtering ---")
    print("Ketik 'exit' untuk keluar.\n")
    
    try:
        while True:
            # Input dari user
            domain = input("Masukkan domain: ").strip()
            
            if not domain:
                continue
            
            if domain.lower() == 'exit':
                print("Menutup client...")
                break
            
            try:
                # Mengirim request domain ke server
                client_socket.sendto(domain.encode('utf-8'), (server_host, server_port))
                
                # Menerima respon dari server
                data, _ = client_socket.recvfrom(1024)
                response = data.decode('utf-8')
                
                # Pemetaan respon ke output user
                if response == "ERROR_NOT_FOUND":
                    print("Server: Domain tidak ditemukan!")
                elif response == "ERROR_BLOCKED":
                    print("Server: Domain diblokir!")
                else:
                    # Jika bukan kode error, maka itu adalah IP Address
                    print(f"Server: IP {domain} = {response}")
                
                print() # Line break untuk keterbacaan
                
            except socket.timeout:
                print("Server: Koneksi timeout (Server mungkin mati).\n")
            except Exception as e:
                print(f"Terjadi kesalahan: {e}\n")
                
    except KeyboardInterrupt:
        print("\nSesi diakhiri.")
    finally:
        client_socket.close()

if __name__ == "__main__":
    start_client()