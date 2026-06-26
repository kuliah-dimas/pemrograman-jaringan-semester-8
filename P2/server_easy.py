import socket
import ipaddress

# Database DNS sederhana dalam bentuk dictionary
dns_database = {
    "google.com": "142.250.190.46",
    "facebook.com": "157.240.22.35",
    "yahoo.com": "74.6.231.21"
}

def validate_ip(ip):
    """Memvalidasi format IP address."""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False

def resolve_domain(domain):
    """
    Logika resolusi domain. Jika tidak ada, meminta input manual dari admin di sisi server.
    """
    domain = domain.lower().strip()
    if domain in dns_database:
        return dns_database[domain]
    
    print(f"\n[!] Domain '{domain}' tidak ada dalam database.")
    while True:
        ip = input(f"Masukkan IP untuk domain ini: ").strip()
        if validate_ip(ip):
            dns_database[domain] = ip
            print(f"Berhasil menyimpan: {domain} -> {ip}")
            return ip
        else:
            print("Format IP tidak valid! Masukkan kembali (contoh: 1.1.1.1).")

def start_server(host='127.0.0.1', port=50053):
    """
    Menginisialisasi DNS Server berbasis UDP.
    """
    # Menggunakan UDP (SOCK_DGRAM)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        server_socket.bind((host, port))
        print(f"DNS Server Interaktif (UDP) berjalan di {host}:{port}...")
        
        while True:
            # Menerima paket data dari client
            data, client_address = server_socket.recvfrom(1024)
            print(f"\nRequest masuk dari: {client_address}")
            
            domain = data.decode('utf-8').strip()
            if not domain:
                continue
                
            print(f"Mencari domain: {domain}")
            
            # Mendapatkan IP address (bisa memicu input admin jika domain baru)
            ip_result = resolve_domain(domain)
            
            # Mengirimkan hasil kembali ke client
            server_socket.sendto(ip_result.encode('utf-8'), client_address)
            print(f"Respon dikirim ke {client_address}: {ip_result}")
            
    except Exception as e:
        print(f"Error pada server: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_server()