import socket
import threading
import tkinter as tk
import random

CHUNKSIZE = 1024
peers = {}
colors = ["red", "blue", "green", "purple", "orange", "brown", "pink", "cyan"]

def handle_receive(conn, canvas):
    while True:
        try:
            data = conn.recv(CHUNKSIZE).decode("utf-8")
            if not data:
                break
            x, y, color = data.split(",")
            x, y = int(x), int(y)
            canvas.create_oval(x, y, x+4, y+4, fill=color, outline=color)
        except:
            break

def broadcast(msg):
    for conn in peers.keys():
        try:
            conn.send(msg.encode("utf-8"))
        except:
            pass

def start_host(port, canvas):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", port))
    server.listen()
    print(f"[HOST] Running on port {port}")

    def accept_loop():
        while True:
            conn, addr = server.accept()
            # assign warna random ke user baru
            user_color = random.choice(colors)
            peers[conn] = user_color
            print(f"[JOIN] {addr} dengan warna {user_color}")
            threading.Thread(target=handle_receive, args=(conn, canvas), daemon=True).start()

    threading.Thread(target=accept_loop, daemon=True).start()

def start_client(ip, port, canvas):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((ip, port))
    # assign warna random untuk client sendiri
    user_color = random.choice(colors)
    peers[client] = user_color
    print(f"Terhubung ke host! Warna kamu: {user_color}")

    threading.Thread(target=handle_receive, args=(client, canvas), daemon=True).start()

def main():
    print("=== P2P WHITEBOARD ===")
    print("1. Host")
    print("2. Client")
    pilihan = input("Pilih: ")

    root = tk.Tk()
    root.title("P2P Whiteboard")
    canvas = tk.Canvas(root, width=600, height=400, bg="white")
    canvas.pack()

    if pilihan == "1":
        port = int(input("Port: "))
        start_host(port, canvas)
    elif pilihan == "2":
        ip = input("IP host: ")
        port = int(input("Port: "))
        start_client(ip, port, canvas)

    def draw(event):
        # ambil warna user pertama (self)
        if peers:
            my_color = list(peers.values())[0]
        else:
            my_color = "black"
        x, y = event.x, event.y
        canvas.create_oval(x, y, x+4, y+4, fill=my_color, outline=my_color)
        broadcast(f"{x},{y},{my_color}")

    canvas.bind("<B1-Motion>", draw)
    root.mainloop()

if __name__ == "__main__":
    main()