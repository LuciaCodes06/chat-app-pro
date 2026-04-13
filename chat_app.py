import socket
import threading
import tkinter as tk
from tkinter import simpledialog, scrolledtext, messagebox

class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat App PRO")
        self.root.geometry("500x600")
        
        self.username = simpledialog.askstring("Name", "Enter your name")
        if not self.username:
            self.username = "Anonymous"
        
        self.text_area = scrolledtext.ScrolledText(root, state='disabled')
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        frame = tk.Frame(root)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.entry = tk.Entry(frame)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", lambda e: self.send())
        
        tk.Button(frame, text="Send", command=self.send).pack(side=tk.RIGHT, padx=5)
        
        button_frame = tk.Frame(root)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Button(button_frame, text="Start Server", command=self.start_server).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Connect to Server", command=self.start_client).pack(side=tk.LEFT, padx=5)
        
        self.conn = None
        self.running = True
        
    def log(self, msg):
        self.text_area.configure(state='normal')
        self.text_area.insert(tk.END, msg + "\n")
        self.text_area.see(tk.END)
        self.text_area.configure(state='disabled')
    
    def start_server(self):
        threading.Thread(target=self.server, daemon=True).start()
    
    def server(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("0.0.0.0", 12345))
            s.listen(1)
            
            self.log("Server started on port 12345. Waiting for connection...")
            self.conn, addr = s.accept()
            self.log(f"Connected to client at {addr}")
            self.receive()
        except Exception as e:
            self.log(f"Server error: {e}")
    
    def start_client(self):
        ip = simpledialog.askstring("Connect", "Enter server IP (default: 127.0.0.1)", initialvalue="127.0.0.1")
        if not ip:
            ip = "127.0.0.1"
        threading.Thread(target=self.client, args=(ip,), daemon=True).start()
    
    def client(self, ip):
        try:
            self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.conn.connect((ip, 12345))
            self.log(f"Connected to server at {ip}:12345")
            self.receive()
        except Exception as e:
            self.log(f"Connection error: {e}")
            messagebox.showerror("Connection Error", f"Could not connect to {ip}:12345\nMake sure the server is running.")
    
    def send(self):
        if not self.conn:
            self.log("Not connected to anyone! Start server or connect first.")
            return
        
        msg_text = self.entry.get().strip()
        if not msg_text:
            return
            
        msg = f"{self.username}: {msg_text}"
        try:
            self.conn.send(msg.encode())
            self.entry.delete(0, tk.END)
        except Exception as e:
            self.log(f"Send error: {e}")
            self.conn = None
    
    def receive(self):
        while self.running:
            try:
                msg = self.conn.recv(1024).decode()
                if not msg:
                    self.log("Connection closed by peer")
                    break
                self.log(msg)
            except Exception as e:
                if self.running:
                    self.log(f"Connection lost: {e}")
                break
        
        self.conn = None

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApp(root)
    root.mainloop()