import os
import boto3
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# Initialize S3 client
s3 = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

# Generate RSA key pair
def generate_keys():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()

    # Save private key
    with open("private_key.pem", "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Save public key
    with open("public_key.pem", "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("✅ RSA key pair generated: private_key.pem & public_key.pem")


# Encrypt file
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import secrets

def encrypt_file(file_path, public_key_path):
    # Generate a random 32-byte AES key
    aes_key = secrets.token_bytes(32)
    iv = secrets.token_bytes(16)

    # Read file contents
    with open(file_path, "rb") as f:
        data = f.read()

    # Encrypt with AES
    cipher = Cipher(algorithms.AES(aes_key), modes.CFB(iv))
    encryptor = cipher.encryptor()
    encrypted_data = encryptor.update(data) + encryptor.finalize()

    # Encrypt AES key with RSA
    with open(public_key_path, "rb") as key_file:
        public_key = serialization.load_pem_public_key(key_file.read())

    encrypted_aes_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Save encrypted file
    enc_file_path = file_path + ".enc"
    with open(enc_file_path, "wb") as f:
        f.write(iv + encrypted_data)  # prepend IV

    # Save encrypted AES key
    key_file_path = file_path + ".key"
    with open(key_file_path, "wb") as f:
        f.write(encrypted_aes_key)

    print(f"Encrypted file saved as: {enc_file_path}")
    print(f"Encrypted AES key saved as: {key_file_path}")

    return enc_file_path, key_file_path


# Upload to S3
def upload_to_s3(file_path):
    file_name = os.path.basename(file_path)
    s3.upload_file(file_path, S3_BUCKET_NAME, file_name)
    print(f"☁️ Uploaded {file_name} to S3 bucket: {S3_BUCKET_NAME}")


# Main Function
if __name__ == "__main__":
    if not os.path.exists("public_key.pem"):
        generate_keys()

    file_to_encrypt = input("Enter the path of the file to encrypt and upload: ").strip()
    encrypted_file, encrypted_key = encrypt_file(file_to_encrypt, "public_key.pem")
    upload_to_s3(encrypted_file)
    upload_to_s3(encrypted_key)

