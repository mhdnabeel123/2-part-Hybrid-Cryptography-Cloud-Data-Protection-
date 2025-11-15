import os
import sys
from crypto_manager import HybridCryptoManager
from aws_manager import AWSManager

class HybridCryptoCloudApp:
    def __init__(self):
        self.crypto_manager = HybridCryptoManager()
        self.aws_manager = AWSManager()
    
    def encrypt_and_upload(self, data, filename):
        """Encrypt data and upload to cloud"""
        print(f"Encrypting data...")
        encrypted_data = self.crypto_manager.encrypt_data(data)
        
        print(f"Uploading to cloud...")
        success = self.aws_manager.upload_encrypted_data(
            encrypted_data, 
            filename,
            metadata={'original-filename': filename}
        )
        
        if success:
            print("✅ Encryption and upload completed successfully!")
        else:
            print("❌ Upload failed!")
        
        return success
    
    def download_and_decrypt(self, filename):
        """Download from cloud and decrypt data"""
        print(f"Downloading from cloud...")
        encrypted_data = self.aws_manager.download_encrypted_data(filename)
        
        if encrypted_data is None:
            print("❌ Download failed!")
            return None
        
        print(f"Decrypting data...")
        try:
            decrypted_data = self.crypto_manager.decrypt_data(encrypted_data)
            print("✅ Decryption completed successfully!")
            return decrypted_data
        except Exception as e:
            print(f"❌ Decryption failed: {str(e)}")
            return None
    
    def list_files(self):
        """List all encrypted files in cloud"""
        files = self.aws_manager.list_encrypted_files()
        
        if not files:
            print("No encrypted files found in cloud storage.")
            return
        
        print("\n📁 Encrypted Files in Cloud:")
        print("-" * 50)
        for i, file in enumerate(files, 1):
            print(f"{i}. {file['key']}")
            print(f"   Size: {file['size']} bytes")
            print(f"   Modified: {file['last_modified']}")
            print()
    
    def demo_workflow(self):
        """Demonstrate complete hybrid cryptography workflow"""
        print("\n" + "="*60)
        print("🔐 HYBRID CRYPTOGRAPHY CLOUD PROTECTION DEMO")
        print("="*60)
        
        # Sample data to encrypt
        sample_data = """
        This is sensitive data that needs cloud protection!
        It contains confidential information that should be 
        securely stored in the cloud using hybrid cryptography.
        
        Credit Card: 4111-1111-1111-1111
        SSN: 123-45-6789
        Password: MySuperSecretPassword123!
        """
        
        filename = "confidential-data.txt"
        
        print("\n1. 🔒 ENCRYPTION & UPLOAD PHASE")
        print("-" * 30)
        self.encrypt_and_upload(sample_data, filename)
        
        print("\n2. 📋 CLOUD STORAGE CONTENTS")
        print("-" * 30)
        self.list_files()
        
        print("\n3. 🔓 DOWNLOAD & DECRYPTION PHASE")
        print("-" * 30)
        decrypted_data = self.download_and_decrypt(filename)
        
        if decrypted_data:
            print("\n4. 📊 RESULTS")
            print("-" * 30)
            print("✅ Original data recovered successfully!")
            print(f"📝 Decrypted content preview: {decrypted_data[:100]}...")
        
        print("\n5. 🧹 CLEANUP (Optional)")
        print("-" * 30)
        choice = input("Delete demo file from cloud? (y/n): ").lower()
        if choice == 'y':
            self.aws_manager.delete_file(filename)
            print("Demo file deleted.")

def main():
    app = HybridCryptoCloudApp()
    
    while True:
        print("\n" + "="*50)
        print("🔐 HYBRID CRYPTOGRAPHY CLOUD MANAGER")
        print("="*50)
        print("1. Encrypt & Upload File")
        print("2. Download & Decrypt File") 
        print("3. List Cloud Files")
        print("4. Run Complete Demo")
        print("5. Exit")
        print("-"*50)
        
        choice = input("Choose option (1-5): ").strip()
        
        if choice == '1':
            data = input("Enter data to encrypt: ")
            filename = input("Enter filename for cloud storage: ")
            app.encrypt_and_upload(data, filename)
            
        elif choice == '2':
            filename = input("Enter filename to download: ")
            result = app.download_and_decrypt(filename)
            if result:
                print(f"\nDecrypted content:\n{result}")
                
        elif choice == '3':
            app.list_files()
            
        elif choice == '4':
            app.demo_workflow()
            
        elif choice == '5':
            print("Goodbye! 👋")
            break
            
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()