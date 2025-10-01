import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import hashlib

class EncryptionEngine:
    def __init__(self):
        self.master_key = self.generate_master_key()
        
    def generate_master_key(self):
        """Генерация мастер-ключа из системных параметров"""
        system_info = str(os.getpid()) + str(os.urandom(32)) + str(hashlib.sha256(os.urandom(1024)).hexdigest())
        return hashlib.sha512(system_info.encode()).digest()
    
    def encrypt_data(self, data):
        """Шифрование данных с помощью AES-256"""
        if isinstance(data, str):
            data = data.encode()
        
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_key))
        fernet = Fernet(key)
        
        encrypted = fernet.encrypt(data)
        return salt + encrypted
    
    def decrypt_data(self, encrypted_data):
        """Дешифрование данных"""
        salt = encrypted_data[:16]
        encrypted = encrypted_data[16:]
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_key))
        fernet = Fernet(key)
        
        return fernet.decrypt(encrypted)
    
    def encrypt_file(self, filepath):
        """Шифрование файла"""
        with open(filepath, 'rb') as f:
            data = f.read()
        
        encrypted = self.encrypt_data(data)
        
        with open(filepath + '.encrypted', 'wb') as f:
            f.write(encrypted)
        
        os.remove(filepath)
        return filepath + '.encrypted'
    
    def decrypt_file(self, encrypted_file):
        """Дешифрование файла"""
        with open(encrypted_file, 'rb') as f:
            encrypted_data = f.read()
        
        decrypted = self.decrypt_data(encrypted_data)
        original_path = encrypted_file.replace('.encrypted', '')
        
        with open(original_path, 'wb') as f:
            f.write(decrypted)
        
        os.remove(encrypted_file)
        return original_path
