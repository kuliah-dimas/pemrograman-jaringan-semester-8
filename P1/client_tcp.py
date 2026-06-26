import socket

# Client Configuration
HOST = 'localhost'
PORT = 1234

def start_client():
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((HOST, PORT))
        print(f"Connected to server at {HOST}:{PORT}")

        while True:
            print("1. Register")
            print("2. Login")
            print("3. Exit")
            choice = input("Pilih menu (1/2/3): ")

            if choice == '1':
                print("\nPendaftaran")
                username = input("Masukkan Username Baru: ")
                password = input("Masukkan Password Baru: ")
                client_socket.send(f"REGISTER|{username}|{password}".encode('utf-8'))
                response = client_socket.recv(1024).decode('utf-8')
                print(f"Server: {response}")

            elif choice == '2':
                print("\nLogin")
                username = input("Masukkan Username: ")
                password = input("Masukkan Password: ")
                client_socket.send(f"LOGIN|{username}|{password}".encode('utf-8'))
                response = client_socket.recv(1024).decode('utf-8')
                print(f"Server: {response}")

            elif choice == '3':
                print("Exiting...")
                break
            else:
                print("Pilihan tidak valid.")

    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        client_socket.close()
        print("Connection closed.")

if __name__ == "__main__":
    start_client()