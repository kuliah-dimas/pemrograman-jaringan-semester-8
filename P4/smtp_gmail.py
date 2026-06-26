import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import time
from datetime import datetime

def get_smtp_config(email):
    """Mendapatkan konfigurasi SMTP berdasarkan domain email."""
    domain = email.split("@")[-1].lower()
    
    providers = {
        "gmail.com": ("smtp.gmail.com", 587),
        "outlook.com": ("smtp.office365.com", 587),
        "hotmail.com": ("smtp.office365.com", 587),
        "yahoo.com": ("smtp.mail.yahoo.com", 587),
        "icloud.com": ("smtp.mail.me.com", 587)
    }
    
    return providers.get(domain, ("smtp.gmail.com", 587))  # Default ke Gmail jika tidak dikenal

def send_email():
    # --- CONFIGURATION ---
    sender_email = "dimassfeb@gmail.com"  # Masukkan email pengirim di sini
    app_password = "uplafmujpydlvexw"     # Masukkan App Password / Password aplikasi
    
    smtp_server, smtp_port = get_smtp_config(sender_email)
    
    # --- SCHEDULING SETUP ---
    # Kosongkan ("") jika ingin kirim langsung. 
    # Format: "YYYY-MM-DD HH:MM:SS" (Contoh: "2026-04-30 14:30:00")
    schedule_time_str = "2026-04-30 12:56:00" 
    
    if schedule_time_str:
        target_time = datetime.strptime(schedule_time_str, "%Y-%m-%d %H:%M:%S")
        print(f"Email dijadwalkan pada: {target_time}")
        
        while datetime.now() < target_time:
            remaining = target_time - datetime.now()
            # Tampilkan sisa waktu setiap 10 detik agar tidak memenuhi log
            if remaining.seconds % 10 == 0:
                print(f"Menunggu... Sisa waktu: {str(remaining).split('.')[0]}", end="\r")
            time.sleep(1)
        print("\nWaktunya mengirim!")

    print(f"Menggunakan server: {smtp_server}:{smtp_port}")
    
    recipients = ["dimasanakbaek09@gmail.com", "buildwithdimas@gmail.com", "shabrinadzakiyahadani@gmail.com"]
    cc_recipients = ["another-email@example.com"]  # Email untuk CC
    
    # --- MESSAGE SETUP ---
    subject = "Test Email dari Python SMTP"
    body = "Halo! Ini adalah pesan percobaan yang dikirim menggunakan smtplib di Python ke beberapa penerima."
    
    # --- VALIDATION ---
    if not subject or subject.isspace():
        print("Kesalahan: Subjek email tidak boleh kosong!")
        return
    
    if not recipients:
        print("Kesalahan: Daftar penerima tidak boleh kosong!")
        return

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = ", ".join(recipients)
    message["Cc"] = ", ".join(cc_recipients)
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))
    
    # --- ATTACHMENT SETUP ---
    file_path = "document.pdf"  # Ganti dengan nama file Anda (misal: test.txt, image.jpg)
    
    if os.path.exists(file_path):
        print(f"Menempelkan file: {file_path}")
        with open(file_path, "rb") as attachment:
            # Bagian MIMEBase untuk file
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            
        # Encode ke base64
        encoders.encode_base64(part)
        
        # Tambahkan header
        part.add_header(
            "Content-Disposition",
            f"attachment; filename= {os.path.basename(file_path)}",
        )
        
        # Masukkan ke message
        message.attach(part)
    else:
        print(f"Peringatan: File {file_path} tidak ditemukan. Mengirim email tanpa lampiran.")
    
    try:
        # --- SMTP CONNECTION ---
        print(f"Menghubungkan ke {smtp_server}...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Mengamankan koneksi
        
        print("Sedang login...")
        server.login(sender_email, app_password)
        
        print(f"Mengirim email ke: {', '.join(recipients)}")
        if cc_recipients:
            print(f"CC ke: {', '.join(cc_recipients)}")
        server.send_message(message)
        
        print("Email berhasil dikirim!")
        
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")
        
    finally:
        server.quit()
        print("Koneksi ditutup.")

if __name__ == "__main__":
    send_email()
