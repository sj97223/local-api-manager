import base64
import os
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class SecurityManager:
    """
    Singleton class managing AES encryption for sensitive data (API keys).
    
    It derives a symmetric key from a master password using PBKDF2HMAC
    and uses Fernet (AES-128-CBC) for encryption/decryption.
    """
    _instance = None
    _fernet: Optional[Fernet] = None
    
    # In a production environment, this salt should be random and stored securely (e.g., in a config file or env var).
    # For this local gateway MVP, we use a constant salt to ensure the same password always yields the same key.
    _SALT = b'local_ai_gateway_static_salt_v1'

    @classmethod
    def get_instance(cls):
        """Returns the singleton instance of SecurityManager."""
        if cls._instance is None:
            cls._instance = SecurityManager()
        return cls._instance

    def initialize(self, password: str):
        """
        Derives an encryption key from the session master password and initializes Fernet.
        
        Args:
            password (str): The master password provided by environment or user.
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self._SALT,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        self._fernet = Fernet(key)

    def encrypt(self, plaintext: str) -> bytes:
        """
        Encrypts a plaintext string.
        
        Args:
            plaintext (str): The sensitive string to encrypt.
            
        Returns:
            bytes: The encrypted ciphertext.
            
        Raises:
            RuntimeError: If initialize() has not been called.
        """
        if not self._fernet:
            raise RuntimeError("SecurityManager not initialized. Call initialize() with master password first.")
        if not plaintext:
            return b""
        return self._fernet.encrypt(plaintext.encode())

    def decrypt(self, ciphertext: bytes) -> str:
        """
        Decrypts ciphertext bytes.
        
        Args:
            ciphertext (bytes): The encrypted bytes to decrypt.
            
        Returns:
            str: The original plaintext string.
            
        Raises:
            RuntimeError: If initialize() has not been called.
            cryptography.fernet.InvalidToken: If decryption fails (wrong key/corrupt data).
        """
        if not self._fernet:
            raise RuntimeError("SecurityManager not initialized. Call initialize() with master password first.")
        if not ciphertext:
            return ""
        return self._fernet.decrypt(ciphertext).decode()

security_manager = SecurityManager.get_instance()
