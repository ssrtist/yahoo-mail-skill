import imaplib
import smtplib
import email
from email.header import decode_header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import sys
import subprocess
import re

def get_credentials():
    # Try secret file first
    secret_path = os.path.join(os.getcwd(), '.secret_yahoo_pass')
    if os.path.exists(secret_path):
        with open(secret_path, 'r') as f:
            content = f.read()
            email_match = re.search(r'YAHOO_EMAIL=(.*)', content)
            pass_match = re.search(r'YAHOO_APP_PASS=(.*)', content)
            if email_match and pass_match:
                return email_match.group(1).strip(), pass_match.group(1).strip()
    return None, None

def search_mail(query):
    username, password = get_credentials()
    if not username or not password:
        print("Error: Credentials not found.")
        return

    try:
        mail = imaplib.IMAP4_SSL('imap.mail.yahoo.com')
        mail.login(username, password)
        res, data = mail.select('Inbox')
        if res != 'OK':
            print(f"Error selecting Inbox: {res}")
            return
        
        if isinstance(query, (list, tuple)):
            status, messages = mail.search(None, *query)
        else:
            status, messages = mail.search(None, query)

        if status != 'OK':
            print(f"Error searching: {status}")
            return

        mail_ids = messages[0].split()
        if not mail_ids:
            print("No emails found matching the query.")
            return

        print(f"Found {len(mail_ids)} emails matching query.")
        
        for idx, i in enumerate(reversed(mail_ids), 1):
            res, msg_data = mail.fetch(i, '(RFC822)')
            for response in msg_data:
                if isinstance(response, tuple):
                    msg = email.message_from_bytes(response[1])
                    subject, encoding = decode_header(msg['Subject'])[0]
                    if isinstance(subject, bytes):
                        try:
                            subject = subject.decode(encoding if encoding else 'utf-8')
                        except:
                            subject = subject.decode('latin-1')
                    date = msg.get('Date')
                    from_ = msg.get('From')
                    print(f"[{idx}] {date} | {from_} | {subject}")
        mail.logout()
    except Exception as e:
        print(f"Error: {e}")

def read_mail(mail_id):
    username, password = get_credentials()
    if not username or not password:
        print("Error: Credentials not found.")
        return

    try:
        mail = imaplib.IMAP4_SSL('imap.mail.yahoo.com')
        mail.login(username, password)
        mail.select('Inbox')
        
        res, msg_data = mail.fetch(str(mail_id), '(RFC822)')
        for response in msg_data:
            if isinstance(response, tuple):
                msg = email.message_from_bytes(response[1])
                print(f"Subject: {msg['Subject']}")
                print(f"From: {msg['From']}")
                print(f"Date: {msg['Date']}")
                print("-" * 20)
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            print(part.get_payload(decode=True).decode())
                else:
                    print(msg.get_payload(decode=True).decode())
        mail.logout()
    except Exception as e:
        print(f"Error: {e}")

def send_mail(to, subject, body):
    username, password = get_credentials()
    if not username or not password:
        print("Error: Credentials not found.")
        return

    try:
        msg = MIMEMultipart()
        msg['From'] = username
        msg['To'] = to
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP_SSL('smtp.mail.yahoo.com', 465)
        server.login(username, password)
        server.send_message(msg)
        server.quit()
        print("Email sent successfully.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python yahoo_mail_client.py [search|read|send] [args...]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "search":
        search_mail(sys.argv[2:] if len(sys.argv) > 2 else ('ALL',))
    elif cmd == "read":
        if len(sys.argv) < 3:
            print("Usage: python yahoo_mail_client.py read [mail_id]")
        else:
            read_mail(sys.argv[2])
    elif cmd == "send":
        if len(sys.argv) < 5:
            print("Usage: python yahoo_mail_client.py send [to] [subject] [body]")
        else:
            send_mail(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print(f"Unknown command: {cmd}")
