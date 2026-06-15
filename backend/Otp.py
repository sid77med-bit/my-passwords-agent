import os
from dotenv import load_dotenv
import pyotp
import smtplib
from email.mime.text import MIMEText

load_dotenv()


class OTP:
    def __init__(self):
        self.sender_email = os.getenv("SMTP_EMAIL")
        self.app_password = os.getenv("SMTP_APP_PASSWORD")
        self.receiver_email = os.getenv("EMAIL")
        self.secret = os.getenv("OTP_SECRET")
        self.totp = pyotp.TOTP(self.secret, interval=600)

    def generate_otp(self) -> str:
        return self.totp.now()

    def verify_otp(self, otp: str) -> bool:
        return self.totp.verify(otp, valid_window=1)

    def send_otp(self):
        otp_code = self.generate_otp()

        message = f"""
        <html>
        <body>
            <p> Bonjour, </p> 
                <h2> Voici votre code OTP :</h2> 
                <h1> {otp_code} </h1> 
              <p> Ce code expire dans 10 min. </p>
        </body>
        </html>
        """

        msg = MIMEText(message, "html")
        msg["Subject"] = "Votre code OTP"
        msg["From"] = self.sender_email
        msg["To"] = self.receiver_email

        try:
            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(self.sender_email, self.app_password)
                server.send_message(msg)

            print("Email envoyé avec succès.")
            return True

        except Exception as e:
            print("Erreur envoi email :", e)
            return False
        
if __name__=="__main__":        
    print(pyotp.random_base32())