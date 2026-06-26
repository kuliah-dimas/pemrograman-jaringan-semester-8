import socket

# --- Business Logic & Data Structures ---

# Database mapping domain ke IP
dns_database = {
    "google.com": "142.250.190.46",
    "facebook.com": "157.240.22.35",
    "github.com": "140.82.121.4",
    "openai.com": "13.107.246.69"
}

# Daftar domain yang diblokir
blocked_list = {
    "zoom.com",
    "binance.com",
    "truthsocial.com"
}

def check_domain_status(domain):
    """
    Memeriksa status domain: BLOCKED, FOUND, atau NOT_FOUND.
    """
    domain = domain.lower().strip()
    
    # Check filtering/blocking first
    if domain in blocked_list:
        return "BLOCKED", None
    
    # Check in database
    if domain in dns_database:
        return "FOUND", dns_database[domain]
    
    return "NOT_FOUND", None

# --- Networking Logic ---

def start_server(host='127.0.0.1', port=50053):
    """
    Menjalankan DNS Server berbasis UDP dengan fitur filtering.
    """
    # Inisialisasi UDP Socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        server_socket.bind((host, port))
        print("DNS Server berjalan...")
        
        while True:
            # Menerima data dari client
            data, client_address = server_socket.recvfrom(1024)
            
            # Mencatat log koneksi client (UDP bersifat connectionless, mencatat per paket)
            print(f"Terhubung: {client_address}")
            
            domain_requested = data.decode('utf-8').strip()
            print(f"Request domain: {domain_requested}")
            
            if not domain_requested:
                continue
            
            # Proses filtering dan resolusi
            status, result = check_domain_status(domain_requested)
            
            # Format respon
            if status == "BLOCKED":
                response = "ERROR_BLOCKED"
            elif status == "FOUND":
                response = result # Mengembalikan IP Address
            else:
                response = "ERROR_NOT_FOUND"
            
            # Mengirimkan respon ke client
            server_socket.sendto(response.encode('utf-8'), client_address)
            
    except Exception as e:
        print(f"Terjadi kesalahan pada server: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_server()