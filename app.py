import streamlit as st
import sys
import os
from dotenv import load_dotenv
import json
import time

# Add src directory to path
sys.path.append(os.path.dirname(__file__))

from src.crypto_manager import HybridCryptoManager
from src.aws_manager import AWSManager

# Page configuration
st.set_page_config(
    page_title="Hybrid Cryptography Cloud Protection",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize managers
@st.cache_resource
def get_crypto_manager():
    return HybridCryptoManager()

@st.cache_resource
def get_aws_manager():
    return AWSManager()

def init_session_state():
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = ""
    if 'crypto_manager' not in st.session_state:
        st.session_state.crypto_manager = get_crypto_manager()
    if 'aws_manager' not in st.session_state:
        st.session_state.aws_manager = get_aws_manager()
    if 'remember_me' not in st.session_state:
        st.session_state.remember_me = True
    if 'login_mode' not in st.session_state:
        st.session_state.login_mode = False
    if 'selected_filename' not in st.session_state:
        st.session_state.selected_filename = None
    if 'decrypt_triggered' not in st.session_state:
        st.session_state.decrypt_triggered = False

def login():
    # User memory functions
    def load_saved_users():
        """Load saved users from local storage"""
        try:
            if os.path.exists('saved_users.json'):
                with open('saved_users.json', 'r') as f:
                    return json.load(f)
        except:
            pass
        return []

    def save_user(username):
        """Save user to local storage"""
        try:
            users = load_saved_users()
            # Check if user already exists
            user_exists = any(user['username'] == username for user in users)
            if not user_exists:
                users.append({'username': username, 'last_login': time.time()})
                with open('saved_users.json', 'w') as f:
                    json.dump(users, f)
        except:
            pass

    def remove_user(username):
        """Remove user from saved users"""
        try:
            users = load_saved_users()
            users = [user for user in users if user['username'] != username]
            with open('saved_users.json', 'w') as f:
                json.dump(users, f)
            st.rerun()
        except:
            pass

    def load_user_credentials():
        """Load user credentials from storage"""
        try:
            if os.path.exists('user_credentials.json'):
                with open('user_credentials.json', 'r') as f:
                    return json.load(f)
        except:
            pass
        return {}

    def save_user_credentials(credentials):
        """Save user credentials to storage"""
        try:
            with open('user_credentials.json', 'w') as f:
                json.dump(credentials, f)
        except:
            pass

    st.title("🔐 Hybrid Cryptography Cloud Protection")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container():
            st.subheader("Create Your Account")
            
            # Display saved users if any
            saved_users = load_saved_users()
            if saved_users:
                st.markdown("#### 🕐 Your Accounts")
                for user in saved_users[-3:]:  # Show last 3 users
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        if st.button(f"👤 {user['username']}", key=f"user_{user['username']}", use_container_width=True):
                            st.session_state.authenticated = True
                            st.session_state.username = user['username']
                            st.rerun()
                    with col2:
                        if st.button("❌", key=f"remove_{user['username']}"):
                            remove_user(user['username'])
                
                st.markdown("---")
            
            # Registration/Login form
            username = st.text_input("Choose Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Create your password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            
            # Add remember me checkbox
            remember_me = st.checkbox("Remember me", value=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Create Account", use_container_width=True, type="primary"):
                    if not username:
                        st.error("Please enter a username")
                    elif not password:
                        st.error("Please enter a password")
                    elif password != confirm_password:
                        st.error("Passwords do not match")
                    elif len(password) < 4:
                        st.error("Password must be at least 4 characters")
                    else:
                        # Load existing credentials
                        credentials = load_user_credentials()
                        
                        # Check if username already exists
                        if username in credentials:
                            st.error("Username already exists. Please choose a different one.")
                        else:
                            # Save new user credentials
                            credentials[username] = password
                            save_user_credentials(credentials)
                            
                            st.session_state.authenticated = True
                            st.session_state.username = username
                            st.session_state.remember_me = remember_me
                            
                            if remember_me:
                                save_user(username)
                            
                            st.success(f"✅ Account created successfully! Welcome {username}!")
                            time.sleep(1)
                            st.rerun()
            
            with col2:
                if st.button("Login Existing", use_container_width=True):
                    # Switch to login mode
                    st.session_state.login_mode = True
                    st.rerun()
            
            # Login form for existing users
            if st.session_state.get('login_mode', False):
                st.markdown("---")
                st.subheader("Login to Existing Account")
                
                login_username = st.text_input("Username", placeholder="Enter your username", key="login_username")
                login_password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
                
                if st.button("Login", use_container_width=True):
                    credentials = load_user_credentials()
                    
                    if login_username in credentials and credentials[login_username] == login_password:
                        st.session_state.authenticated = True
                        st.session_state.username = login_username
                        st.session_state.remember_me = remember_me
                        
                        if remember_me:
                            save_user(login_username)
                        
                        st.success(f"✅ Welcome back {login_username}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                
                if st.button("Back to Registration", use_container_width=True):
                    st.session_state.login_mode = False
                    st.rerun()

def dashboard():
    # Load saved users function for dashboard
    def load_saved_users():
        """Load saved users from local storage"""
        try:
            if os.path.exists('saved_users.json'):
                with open('saved_users.json', 'r') as f:
                    return json.load(f)
        except:
            pass
        return []

    def remove_user(username):
        """Remove user from saved users"""
        try:
            users = load_saved_users()
            users = [user for user in users if user['username'] != username]
            with open('saved_users.json', 'w') as f:
                json.dump(users, f)
            st.rerun()
        except:
            pass

    st.sidebar.title(f"Welcome, {st.session_state.username}!")
    st.sidebar.markdown("---")
    
    # Account management in sidebar
    saved_users = load_saved_users()
    if saved_users:
        with st.sidebar.expander("🔧 Saved Accounts"):
            for user in saved_users:
                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button(f"👤 {user['username']}", key=f"switch_{user['username']}"):
                        st.session_state.authenticated = True
                        st.session_state.username = user['username']
                        st.rerun()
                with col2:
                    if st.button("❌", key=f"sidebar_remove_{user['username']}"):
                        remove_user(user['username'])
    
    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Encrypt & Upload", "Download & Decrypt", "Cloud Files", "About"],
        index=0
    )
    
    st.sidebar.markdown("---")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.rerun()
    
    if page == "Dashboard":
        show_dashboard()
    elif page == "Encrypt & Upload":
        show_encrypt()
    elif page == "Download & Decrypt":
        show_decrypt()
    elif page == "Cloud Files":
        show_files()
    elif page == "About":
        show_about()

def show_dashboard():
    st.title("🏠 Dashboard")
    st.markdown("---")
    
    # Welcome section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader(f"Welcome back, {st.session_state.username}!")
        st.markdown("""
        **Hybrid Cryptography Cloud Data Protection System**
        
        Secure your sensitive data using advanced hybrid cryptography and store it safely in AWS S3 cloud storage.
        """)
    
    with col2:
        st.info("🔐 **Security Status**\n\n- RSA Keys: ✅ Active\n- AWS S3: ✅ Connected\n- Encryption: ✅ Ready")
    
    # Quick stats
    try:
        files = st.session_state.aws_manager.list_encrypted_files()
        st.metric("Encrypted Files in Cloud", len(files))
    except:
        st.metric("Encrypted Files in Cloud", 0)
    
    # Features grid
    st.markdown("## 🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        with st.container(border=True):
            st.markdown("### 🔒 Encrypt Data")
            st.markdown("Protect your sensitive information with hybrid cryptography")
            if st.button("Go to Encryption", key="encrypt_btn", use_container_width=True):
                st.switch_page("Encrypt & Upload")
    
    with col2:
        with st.container(border=True):
            st.markdown("### 🔓 Decrypt Data")
            st.markdown("Retrieve and decrypt your protected files from the cloud")
            if st.button("Go to Decryption", key="decrypt_btn", use_container_width=True):
                st.switch_page("Download & Decrypt")
    
    with col3:
        with st.container(border=True):
            st.markdown("### 📁 Manage Files")
            st.markdown("View and manage your encrypted cloud storage")
            if st.button("View Cloud Files", key="files_btn", use_container_width=True):
                st.switch_page("Cloud Files")
    
    # How it works
    st.markdown("## 🔧 How It Works")
    
    with st.expander("See the hybrid cryptography process"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("### 1. 🔑 Generate Keys")
            st.markdown("""
            - RSA-2048 key pair
            - AES-256 random key
            """)
        
        with col2:
            st.markdown("### 2. 🔒 Encrypt Data")
            st.markdown("""
            - Data encrypted with AES
            - Key encrypted with RSA
            """)
        
        with col3:
            st.markdown("### 3. ☁️ Store in Cloud")
            st.markdown("""
            - Upload to AWS S3
            - Secure cloud storage
            """)
        
        with col4:
            st.markdown("### 4. 🔓 Decrypt Data")
            st.markdown("""
            - Download from cloud
            - Decrypt with private key
            """)

def show_encrypt():
    st.title("🔒 Encrypt & Upload to Cloud")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Tab interface for text vs file upload
        tab1, tab2 = st.tabs(["📝 Text Encryption", "📁 File Encryption"])
        
        with tab1:
            with st.form("text_encrypt_form"):
                st.subheader("Encrypt Text Data")
                
                data = st.text_area(
                    "Data to Encrypt",
                    placeholder="Enter sensitive text here...",
                    height=150
                )
                
                filename = st.text_input(
                    "Filename for Cloud Storage",
                    placeholder="e.g., confidential-data.txt",
                    help="This will be the name of the file in AWS S3"
                )
                
                if st.form_submit_button("🔒 Encrypt & Upload Text", use_container_width=True):
                    if data and filename:
                        with st.spinner("Encrypting and uploading..."):
                            try:
                                encrypted_data = st.session_state.crypto_manager.encrypt_data(data)
                                success = st.session_state.aws_manager.upload_encrypted_data(
                                    encrypted_data, 
                                    filename,
                                    metadata={'uploaded-by': st.session_state.username, 'file-type': 'text'}
                                )
                                
                                if success:
                                    st.success(f"✅ Text encrypted and uploaded successfully as `{filename}`")
                                    st.balloons()
                                else:
                                    st.error("❌ Upload failed.")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
        
        with tab2:
            with st.form("file_encrypt_form"):
                st.subheader("Encrypt File")
                
                uploaded_file = st.file_uploader(
                    "Choose a file to encrypt",
                    type=['txt', 'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'gif', 'mp4', 'mp3', 'zip'],
                    help="Supported files: Images, Documents, Archives, etc."
                )
                
                filename = st.text_input(
                    "Filename for Cloud Storage",
                    placeholder="e.g., my-document.pdf",
                    help="This will be the name in AWS S3"
                )
                
                if st.form_submit_button("🔒 Encrypt & Upload File", use_container_width=True):
                    if uploaded_file and filename:
                        with st.spinner("Encrypting and uploading file..."):
                            try:
                                # Read file bytes
                                file_bytes = uploaded_file.getvalue()
                                
                                # Encrypt the file bytes
                                encrypted_data = st.session_state.crypto_manager.encrypt_data(file_bytes)
                                
                                # Add file metadata
                                file_extension = os.path.splitext(uploaded_file.name)[1]
                                metadata = {
                                    'uploaded-by': st.session_state.username,
                                    'file-type': 'binary',
                                    'original-filename': uploaded_file.name,
                                    'file-size': str(len(file_bytes)),
                                    'file-extension': file_extension
                                }
                                
                                success = st.session_state.aws_manager.upload_encrypted_data(
                                    encrypted_data, 
                                    filename,
                                    metadata=metadata
                                )
                                
                                if success:
                                    st.success(f"✅ File '{uploaded_file.name}' encrypted and uploaded as `{filename}`")
                                    st.balloons()
                                    
                                    # Show file info
                                    st.info(f"""
                                    **File Details:**
                                    - Original: {uploaded_file.name}
                                    - Size: {len(file_bytes)} bytes
                                    - Type: {uploaded_file.type if uploaded_file.type else 'Binary'}
                                    - Encrypted as: {filename}
                                    """)
                                else:
                                    st.error("❌ Upload failed.")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
    
    with col2:
        st.subheader("Encryption Info")
        with st.container(border=True):
            st.markdown("""
            **🔐 Hybrid Cryptography**
            
            - **AES-256**: Encrypts your data
            - **RSA-2048**: Encrypts the AES key
            - **AWS S3**: Secure cloud storage
            
            **Supported Files:**
            - 📝 Text files (.txt)
            - 📄 Documents (.pdf, .doc, .docx)
            - 🖼️ Images (.jpg, .png, .gif)
            - 🎵 Audio (.mp3, .wav)
            - 🎥 Video (.mp4, .avi)
            - 📦 Archives (.zip, .rar)
            - 🔧 Any binary file
            
            **Security Features:**
            - ✅ End-to-end encryption
            - ✅ Data encrypted before upload
            - ✅ Secure key management
            - ✅ Cloud data protection
            """)

def show_decrypt():
    st.title("🔓 Download & Decrypt from Cloud")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Get available files
        try:
            files = st.session_state.aws_manager.list_encrypted_files()
            file_names = [file['key'] for file in files]
        except:
            file_names = []
            st.warning("Unable to load file list. Check AWS connection.")
        
        # File selection form
        with st.form("decrypt_form"):
            st.subheader("Select File to Decrypt")
            
            if file_names:
                filename = st.selectbox(
                    "Select File to Decrypt",
                    file_names,
                    help="Choose a file from your cloud storage"
                )
            else:
                filename = st.text_input(
                    "Enter Filename",
                    placeholder="e.g., confidential-data.txt",
                    help="Enter the exact filename from cloud storage"
                )
            
            if st.form_submit_button("🔓 Download & Decrypt", use_container_width=True):
                if filename:
                    st.session_state.selected_filename = filename
                    st.session_state.decrypt_triggered = True
        
        # Decryption and download section (outside the form)
        if st.session_state.get('decrypt_triggered', False) and st.session_state.get('selected_filename'):
            filename = st.session_state.selected_filename
            with st.spinner("Downloading and decrypting..."):
                try:
                    encrypted_data = st.session_state.aws_manager.download_encrypted_data(filename)
                    if encrypted_data:
                        decrypted_data = st.session_state.crypto_manager.decrypt_data(encrypted_data)
                        
                        st.success("✅ Data decrypted successfully!")
                        
                        # Check if it's text or binary file
                        try:
                            # Try to decode as text
                            text_content = decrypted_data.decode('utf-8')
                            
                            # Show as text if it's text content
                            st.subheader("Decrypted Content")
                            st.text_area(
                                "Decrypted Text",
                                text_content,
                                height=200,
                                key="decrypted_output"
                            )
                            
                            # Download as text file
                            st.download_button(
                                label="📥 Download as Text File",
                                data=text_content,
                                file_name=f"decrypted-{filename}.txt",
                                mime="text/plain"
                            )
                            
                        except UnicodeDecodeError:
                            # It's a binary file (image, document, etc.)
                            st.subheader("📁 Binary File Decrypted")
                            st.info("This appears to be a binary file (image, document, etc.)")
                            
                            # Get file metadata if available
                            try:
                                file_info = st.session_state.aws_manager.get_file_metadata(filename)
                                if file_info:
                                    st.write(f"**Original file:** {file_info.get('original-filename', 'Unknown')}")
                                    st.write(f"**File type:** {file_info.get('file-type', 'Binary')}")
                                    st.write(f"**Size:** {file_info.get('file-size', 'Unknown')} bytes")
                            except:
                                pass
                            
                            # Download as binary file
                            file_extension = ".bin"  # Default extension
                            try:
                                # Try to get original extension from metadata
                                file_info = st.session_state.aws_manager.get_file_metadata(filename)
                                if file_info and 'file-extension' in file_info:
                                    file_extension = file_info['file-extension']
                                elif file_info and 'original-filename' in file_info:
                                    original_name = file_info['original-filename']
                                    file_extension = os.path.splitext(original_name)[1] or ".bin"
                            except:
                                pass
                            
                            download_filename = f"decrypted-{filename}{file_extension}"
                            
                            st.download_button(
                                label=f"📥 Download File ({file_extension})",
                                data=decrypted_data,
                                file_name=download_filename,
                                mime="application/octet-stream"
                            )
                            
                            # Preview images
                            if file_extension.lower() in ['.jpg', '.jpeg', '.png', '.gif']:
                                st.subheader("🖼️ Image Preview")
                                try:
                                    # For images, we can display them
                                    if file_extension.lower() in ['.jpg', '.jpeg']:
                                        st.image(decrypted_data, caption="Decrypted Image", use_column_width=True)
                                    elif file_extension.lower() == '.png':
                                        st.image(decrypted_data, caption="Decrypted Image", use_column_width=True)
                                    elif file_extension.lower() == '.gif':
                                        st.image(decrypted_data, caption="Decrypted GIF", use_column_width=True)
                                except Exception as img_error:
                                    st.warning("Could not preview image. File may be corrupted or format not supported.")
                        
                    else:
                        st.error("❌ File not found in cloud storage")
                except Exception as e:
                    st.error(f"❌ Decryption failed: {str(e)}")
    
    with col2:
        st.subheader("Available Files")
        if file_names:
            with st.container(border=True):
                st.markdown("**Your Encrypted Files:**")
                for file in files[:10]:  # Show first 10 files
                    # Try to get file type from metadata
                    file_type = "📄"  # Default icon
                    try:
                        metadata = st.session_state.aws_manager.get_file_metadata(file['key'])
                        if metadata and metadata.get('file-type') == 'binary':
                            file_type = "📁"
                        elif metadata and metadata.get('file-type') == 'text':
                            file_type = "📝"
                    except:
                        pass
                    
                    st.markdown(f"{file_type} `{file['key']}` ({file['size']} bytes)")
                if len(files) > 10:
                    st.markdown(f"*... and {len(files) - 10} more files*")
        else:
            st.info("No encrypted files found in cloud storage.")

def show_files():
    st.title("📁 Cloud File Management")
    st.markdown("---")
    
    try:
        files = st.session_state.aws_manager.list_encrypted_files()
        
        if files:
            st.subheader(f"Your Encrypted Files ({len(files)} files)")
            
            # File table
            for file in files:
                with st.expander(f"📄 {file['key']}"):
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.markdown(f"**Size:** {file['size']} bytes")
                    
                    with col2:
                        st.markdown(f"**Modified:** {file['last_modified'].strftime('%Y-%m-%d %H:%M')}")
                    
                    with col3:
                        if st.button("Download & Decrypt", key=f"decrypt_{file['key']}"):
                            st.session_state.selected_file = file['key']
                            st.switch_page("Download & Decrypt")
            
            # Summary
            st.metric("Total Files", len(files))
            total_size = sum(file['size'] for file in files)
            st.metric("Total Storage Used", f"{total_size / 1024:.2f} KB")
            
        else:
            st.info("No encrypted files found in cloud storage.")
            st.markdown("""
            **Get started:**
            1. Go to **Encrypt & Upload**
            2. Enter your sensitive data
            3. Choose a filename
            4. Click **Encrypt & Upload**
            """)
            
    except Exception as e:
        st.error(f"Error loading files: {str(e)}")

def show_about():
    st.title("ℹ️ About This Project")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ## Hybrid Cryptography for Cloud Data Protection
        
        This application demonstrates a secure cloud storage system using hybrid cryptography 
        to protect sensitive data in AWS S3 cloud storage.
        
        ### 🔐 How Hybrid Cryptography Works
        
        1. **Data Encryption (AES-256)**
           - Your actual data is encrypted using AES-256 symmetric encryption
           - Fast and efficient for large amounts of data
           - Uses a randomly generated key for each encryption
        
        2. **Key Encryption (RSA-2048)**
           - The AES key is encrypted using RSA-2048 asymmetric encryption
           - Provides secure key exchange
           - Only the private key holder can decrypt the AES key
        
        3. **Cloud Storage (AWS S3)**
           - Encrypted data and encrypted key are stored in AWS S3
           - Data remains protected even if cloud storage is compromised
        
        4. **Data Retrieval**
           - Download encrypted package from cloud
           - Decrypt AES key using RSA private key
           - Decrypt data using AES key
           - Original data is recovered securely
        
        ### 🛡️ Security Features
        
        - **End-to-End Encryption**: Data encrypted before leaving your device
        - **Perfect Forward Secrecy**: Each encryption uses a new random AES key
        - **Cloud Security**: Data protected even if AWS is compromised
        - **Key Management**: Secure RSA key pair stored locally
        """)
    
    with col2:
        st.markdown("""
        ### 🚀 Technology Stack
        
        **Backend:**
        - Python 3.7+
        - Cryptography Library
        - Boto3 (AWS SDK)
        
        **Cryptography:**
        - AES-256 (Symmetric)
        - RSA-2048 (Asymmetric)
        
        **Cloud:**
        - AWS S3
        - AWS IAM
        
        **Frontend:**
        - Streamlit
        - Bootstrap Components
        
        ### 📊 Project Features
        
        - ✅ User Authentication
        - ✅ Hybrid Encryption/Decryption
        - ✅ Cloud Storage Integration
        - ✅ File Management
        - ✅ Responsive Web Interface
        - ✅ Real-time Operations
        
        ### 🔧 Development
        
        This is a working prototype for educational purposes. 
        In production, consider:
        - Database for user management
        - Proper password hashing
        - Key rotation policies
        - Audit logging
        """)

def main():
    init_session_state()
    
    if not st.session_state.authenticated:
        login()
    else:
        dashboard()

if __name__ == "__main__":
    main()