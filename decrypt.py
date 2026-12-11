
# Decryption
from encrypt_decrypt_fields import Crypto
import os
from dotenv import load_dotenv

load_dotenv()
def decrypt_host(encrypted_data):
    secret_key = os.environ['encrypt_decrypt_fields_KEY']
    return Crypto(secret_key).decrypt_token(encrypted_data.host)

def decrypt_user(encrypted_data):
    secret_key = os.environ['encrypt_decrypt_fields_KEY']
    return Crypto(secret_key).decrypt_token(encrypted_data.username)

def decrypt_pass(encrypted_data):
    secret_key = os.environ['encrypt_decrypt_fields_KEY']
    return Crypto(secret_key).decrypt_token(encrypted_data.password)

