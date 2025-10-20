import os
import boto3
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# Initialize S3 client
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)


# Download files from S3
def download_from_s3(file_name, dest_path):
    s3.download_file(S3_BUCKET_NAME, file_name, dest_path)
    print(f"⬇️ Downloaded {file_name} from S3")


# Decrypt file
def decrypt_file(enc_file_path, enc_key_path, private_key_path):
    # Load private key
    with open(private_key_path, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None
        )

    # Decrypt AES key
    with open(enc_key_path, "rb") as f:
        encrypted_aes_key = f.read()

    aes_key = private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Read encrypted file
    with open(enc_file_path, "rb") as f:
        iv = f.read(16)
        encrypted_data = f.read()

    # Decrypt data using AES key
    cipher = Cipher(algorithms.AES(aes_key), modes.CFB(iv))
    decryptor = cipher.decryptor()
    decrypted_data = decryptor.update(encrypted_data) + decryptor.finalize()

    # Save decrypted file
    decrypted_file = enc_file_path.replace(".enc", "_decrypted.txt")
    with open(decrypted_file, "wb") as f:
        f.write(decrypted_data)

    print(f"File decrypted successfully → {decrypted_file}")
    return decrypted_file


# Main
if __name__ == "__main__":
    enc_file = input("Enter the name of the encrypted file on S3 (e.g. example.txt.enc): ").strip()
    key_file = input("Enter the name of the encrypted key file on S3 (e.g. example.txt.key): ").strip()
    private_key_path = "private_key.pem"

    # Download both files
    download_from_s3(enc_file, enc_file)
    download_from_s3(key_file, key_file)

    # Decrypt
    decrypt_file(enc_file, key_file, private_key_path)
