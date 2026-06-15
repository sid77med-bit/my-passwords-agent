import os
import json
from dotenv import load_dotenv
from pydantic import BaseModel, EmailStr, Field
from langchain_core.tools import tool

from utils import verify_password
from Otp import OTP



load_dotenv()
HASHED_PASSWORD = os.getenv("HASHED_PASSWORD")
EMAIL = os.getenv("EMAIL")
user_otp = OTP()


with open("passwords.json", "r", encoding="utf-8") as f:
    PASSWORDS = json.load(f)
    
    
auth_status = {
    "authenticated": False
}



class LoginRequest(BaseModel):
    email: EmailStr = Field(description="Adresse email de l'utilisateur")
    password: str = Field(description="Mot de passe de l'utilisateur")

class OTPRequest(BaseModel):
    otp: str = Field(description="Code OTP reçu par email")



@tool(args_schema=LoginRequest)
def send_otp(email: str, password: str) -> str:
    """Vérifie l'email et le mot de passe, puis envoie un code OTP par email."""

    if email != EMAIL:
        return "Email ou mot de passe incorrect"

    if not verify_password(password, HASHED_PASSWORD):
        return "Email ou mot de passe incorrect"

    user_otp.send_otp()

    return "Un code OTP vous a été envoyé par email."

@tool(args_schema=OTPRequest)
def otp_authentification(otp: str) -> str:
    """Vérifie le code OTP reçu par email."""

    if not user_otp.verify_otp(otp):
        return "OTP invalide"

    auth_status["authenticated"] = True

    return "Vous êtes bien authentifié. Bienvenue à nouveau Sidou."

@tool
def get_password(service: str) -> str:
    """Retourne les identifiants du service demandé."""

    if not auth_status["authenticated"]:
        return "Vous devez d'abord vous authentifier."

    service = service.lower().strip()

    if service not in PASSWORDS:
        return "Aucun mot de passe trouvé pour ce service."

    account = PASSWORDS[service]

    return (
        f"Service: {service}\n"
        f"Password: {account['password']}"
    )