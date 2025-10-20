# 🔐 Secure S3 File Encryptor

A Python-based cloud security project that encrypts files locally using a hybrid **RSA + AES** encryption scheme before uploading them to **Amazon S3**.  
It ensures data confidentiality — even if your cloud bucket is compromised, your files remain unreadable without the private key.

---

## 🧩 Features
- RSA + AES hybrid encryption for large file security  
- Encrypted file + key are both stored safely in AWS S3  
- AES key is encrypted with RSA for added security  
- Decryption tool retrieves and decrypts files from the cloud  
- Uses `.env` for secure credential storage  

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repo
```bash
git clone https://github.com/yourusername/secure_s3_file_encryptor.git
cd secure_s3_file_encryptor

2️⃣ Create a virtual environment
python -m venv venv
.\venv\Scripts\activate

3️⃣ Install dependencies
pip install boto3 cryptography python-dotenv

4️⃣ Create a .env file
Add your AWS credentials:
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
AWS_REGION=your_region
S3_BUCKET_NAME=your_bucket_name

🔒 Usage
Encrypt & Upload
python scripts/encrypt_upload.py

Decrypt & Download
python scripts/decrypt_download.py

🧠 How It Works

RSA keys are generated (private + public).

A random AES key encrypts the file.

The AES key itself is encrypted with the RSA public key.

Both encrypted file and key are uploaded to S3.

Decryption reverses the process using the RSA private key.

🪪 Author

Cyprian Akanyi (@cyber-cvnt)
💻 Python Developer | Cybersecurity Enthusiast

🚀 This project demonstrates practical cloud data security principles using modern cryptography and AWS.