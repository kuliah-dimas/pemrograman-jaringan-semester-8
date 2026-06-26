import socket
import time
import random
import json

# --- Konfigurasi ---
HOST = '127.0.0.1'
PORT = 9001
TTL_DURATION = 15  # 15 detik

# Struktur Cache: { "domain": (ip_address, expired_timestamp) }
dns_cache = {}

def generate_dynamic_ip(domain):
    """
    Melakukan lookup IP asli dan memodifikasinya agar terlihat 'berubah'/dinamis.
    Ini mensimulasikan perubahan IP setiap kali TTL habis.
    """
    try:
        # Dapatkan IP asli sebagai basis
        real_ip = socket.gethostbyname(domain)
        parts = real_ip.split('.')
        
        # Modifikasi oktet terakhir secara random (1-254) untuk simulasi dynamic IP
        # Pastikan tidak sama dengan yang sebelumnya jika ada di cache (opsional tapi bagus)
        parts[-1] = str(random.randint(1, 254))
        dynamic_ip = '.'.join(parts)
        return dynamic_ip
    except socket.gaierror:
        return None

def start_server():
    # Inisialisasi UDP Socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((HOST, PORT))
    
    print(f"DNS Server (UDP) berjalan di {HOST}:{PORT}...")
    print(f"TTL disetel: {TTL_DURATION} detik\n")

    while True:
        try:
            # Menerima request
            data, addr = server_socket.recvfrom(1024)
            message = data.decode('utf-8').strip()
            
            # Logging Request
            print(f"[REQUEST] {addr} -> {message}")

            # 1. Perintah Khusus: SHOW CACHE
            if message.upper() == "SHOW CACHE":
                # Kirim representasi string dari cache
                cache_info = {d: (ip, round(exp - time.time(), 2)) for d, (ip, exp) in dns_cache.items()}
                response = f"Server Cache: {json.dumps(cache_info, indent=2)}"
                server_socket.sendto(response.encode('utf-8'), addr)
                continue

            domain = message.lower()
            current_time = time.time()

            # 2. Cek Cache
            if domain in dns_cache:
                ip, expiry = dns_cache[domain]
                
                # Cek apakah TTL masih berlaku
                if current_time < expiry:
                    # Masih valid (Hit Cache)
                    response = f"(CACHE) {domain} -> {ip}"
                    print(f"  [HIT] {response}")
                else:
                    # Expired
                    print(f"  [EXPIRED] Cache untuk {domain} telah habis. Melakukan update...")
                    del dns_cache[domain]
                    # Lanjut ke proses lookup
                    status, ip = "LOOKUP", generate_dynamic_ip(domain)
            else:
                # Tidak ada di cache
                status, ip = "LOOKUP", generate_dynamic_ip(domain)

            # 3. Proses Hasil Lookup / Response
            if domain not in dns_cache: # Jika baru saja dihapus atau memang tidak ada
                if ip:
                    # Simpan ke cache baru
                    dns_cache[domain] = (ip, current_time + TTL_DURATION)
                    response = f"(LOOKUP) {domain} -> {ip}"
                    print(f"  [NEW] {response}")
                else:
                    response = f"Error: Domain '{domain}' tidak valid atau tidak ditemukan."
                    print(f"  [ERROR] {response}")

            # Kirim response ke client
            server_socket.sendto(response.encode('utf-8'), addr)

        except Exception as e:
            print(f"Terjadi kesalahan: {e}")

if __name__ == "__main__":
    start_server()