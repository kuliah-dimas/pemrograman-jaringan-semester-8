import imaplib
import email
from email.header import decode_header

def fetch_emails():
    # --- CONFIGURATION ---
    imap_server = "imap.gmail.com"
    email_user = "dimassfeb@gmail.com"    # Ganti dengan email Anda
    app_password = "uplafmujpydlvexw"     # Gunakan App Password yang sama
    
    try:
        # --- IMAP CONNECTION ---
        print(f"Menghubungkan ke {imap_server}...")
        mail = imaplib.IMAP4_SSL(imap_server)
        
        print("Sedang login...")
        mail.login(email_user, app_password)
        
        # Pilih folder (INBOX)
        mail.select("inbox")
        
        # Cari email terbaru (Misal: 5 email terakhir)
        print("Mencari email di INBOX...")
        status, messages = mail.search(None, "ALL")
        email_ids = messages[0].split()
        
        # Ambil 5 email teratas (paling baru)
        latest_email_ids = email_ids[-5:]
        
        print(f"\n--- 5 Email Terbaru ---")
        for e_id in reversed(latest_email_ids):
            # Ambil data email berdasarkan ID
            res, msg_data = mail.fetch(e_id, "(RFC822)")
            
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    # Parse konten email
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Decode subjek
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")
                    
                    # Decode pengirim
                    from_ = msg.get("From")
                    
                    print(f"ID: {e_id.decode()}")
                    print(f"Dari: {from_}")
                    print(f"Subjek: {subject}")
                    print("-" * 30)
        
        # Tutup koneksi
        mail.logout()
        print("\nKoneksi ditutup.")
        
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")

if __name__ == "__main__":
    fetch_emails()
