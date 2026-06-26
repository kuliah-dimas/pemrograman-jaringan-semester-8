import socket

# Server Configuration
HOST = 'localhost'
PORT = 1234

# In-memory user database
users = {}

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen()

    print(f"Server is listening on {HOST}:{PORT}...")

    while True:
        client_socket, address = server_socket.accept()
        print(f"Client from {address} has connected.")
        
        try:
            while True:
                data = client_socket.recv(1024).decode('utf-8')
                if not data:
                    break
                
                parts = data.split('|')
                command = parts[0]
                
                if command == "REGISTER":
                    username, password = parts[1], parts[2]
                    users[username] = password
                    response = f"SUCCESS: User {username} registered."
                    print(f"[AUTH] Registered: {username}")
                
                elif command == "LOGIN":
                    username, password = parts[1], parts[2]
                    if username in users:
                        if users[username] == password:
                            response = "SUCCESS: Login successful."
                            print(f"Login Success: {username}")
                        else:
                            response = "FAIL: Wrong password."
                            print(f"Login Failed (Wrong Pwd): {username}")
                    else:
                        response = "FAIL: User not found."
                        print(f"Login Failed (Not Found): {username}")
                
                else:
                    response = "ERROR: Unknown command."

                client_socket.send(response.encode('utf-8'))
                
        except Exception as e:
            print(f"[ERROR] {e}")
        finally:
            print(f"[DISCONNECTED] {address} disconnected.\n")
            client_socket.close()

if __name__ == "__main__":
    start_server()