import os
import base64
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class HybridCryptoManager:
    def __init__(self, key_dir="keys"):
        self.key_dir = key_dir
        os.makedirs(key_dir, exist_ok=True)
        self.private_key_path = os.path.join(key_dir, "private_key.pem")
        self.public_key_path = os.path.join(key_dir, "public_key.pem")
        
        # Generate or load RSA keys
        self._setup_rsa_keys()
    
    def _setup_rsa_keys(self):
        """Generate RSA key pair if not exists"""
        if not os.path.exists(self.private_key_path):
            print("Generating new RSA key pair...")
            # Generate new RSA key pair
            self.private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            self.public_key = self.private_key.public_key()
            
            # Save private key
            with open(self.private_key_path, "wb") as f:
                f.write(self.private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # Save public key
            with open(self.public_key_path, "wb") as f:
                f.write(self.public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))
            print("RSA keys generated and saved successfully!")
        else:
            print("Loading existing RSA keys...")
            # Load existing keys
            with open(self.private_key_path, "rb") as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                    backend=default_backend()
                )
            
            with open(self.public_key_path, "rb") as f:
                self.public_key = serialization.load_pem_public_key(
                    f.read(),
                    backend=default_backend()
                )
            print("RSA keys loaded successfully!")
    
    def generate_aes_key(self):
        """Generate a random AES-256 key"""
        return os.urandom(32)
    
    def encrypt_data(self, plaintext):
        """
        Hybrid encryption: 
        - Generate random AES key
        - Encrypt data with AES
        - Encrypt AES key with RSA public key
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
        
        # Generate AES key and IV
        aes_key = self.generate_aes_key()
        iv = os.urandom(16)
        
        # Encrypt data with AES
        cipher = Cipher(algorithms.AES(aes_key), modes.CFB(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(plaintext) + encryptor.finalize()
        
        # Encrypt AES key with RSA
        encrypted_aes_key = self.public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # Combine all components
        result = {
            'encrypted_data': base64.b64encode(encrypted_data).decode('utf-8'),
            'encrypted_aes_key': base64.b64encode(encrypted_aes_key).decode('utf-8'),
            'iv': base64.b64encode(iv).decode('utf-8')
        }
        
        return result
    
    def decrypt_data(self, encrypted_package):
        """
        Hybrid decryption:
        - Decrypt AES key with RSA private key
        - Decrypt data with AES key
        """
        try:
            # Extract components
            encrypted_data = base64.b64decode(encrypted_package['encrypted_data'])
            encrypted_aes_key = base64.b64decode(encrypted_package['encrypted_aes_key'])
            iv = base64.b64decode(encrypted_package['iv'])
            
            # Decrypt AES key with RSA private key
            aes_key = self.private_key.decrypt(
                encrypted_aes_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            # Decrypt data with AES
            cipher = Cipher(algorithms.AES(aes_key), modes.CFB(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            decrypted_data = decryptor.update(encrypted_data) + decryptor.finalize()
            
            # Try to decode as string, return bytes if fails
            try:
                return decrypted_data.decode('utf-8')
            except UnicodeDecodeError:
                return decrypted_data
                
        except Exception as e:
            raise Exception(f"Decryption failed: {str(e)}")
    
    def get_public_key_pem(self):
        """Get public key in PEM format"""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )