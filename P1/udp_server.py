import socket
import random

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind(('localhost', 9001))

print('Listening on port 9001...')
while True:
    data, address = server_socket.recvfrom(1024)
    random_num = random.randint(1, 20)
    input_from_client = float(data.decode('utf-8'))
    if input_from_client > random_num:
        result = "Terlalu Besar"
    else:
        result = "Terlalu Kecil"

    if random_num == input_from_client:
        result = f"Angka rahasia adalah {random_num}. Tebakan anda benar!"
    
    server_socket.sendto(result.encode('utf-8'), address)