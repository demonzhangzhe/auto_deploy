from Crypto.Cipher import AES
import base64
import os

def decrypt_aes(plaintext,AES_KEY,AES_IV):
    def unpad(padded: bytes) -> bytes:
        pad_len = padded[-1]
        if pad_len < 1 or pad_len > 16:
            raise ValueError("Invalid padding")
        return padded[:-pad_len]

    # --- Config ---
    key = AES_KEY.encode('utf-8')   # 32-byte key
    iv = AES_IV.encode('utf-8')                   # 16-byte IV



    # --- Decrypt ---
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext_decoded = base64.b64decode(plaintext)
    padded_plaintext = cipher.decrypt(ciphertext_decoded)
    try:
        decrypted = unpad(padded_plaintext).decode()
        #print("🔓 解密后:", decrypted)
        return decrypted
    except Exception as e:
        print("❌ 解密失败:", e)



