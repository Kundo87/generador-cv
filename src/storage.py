import os
import json
from cryptography.fernet import Fernet
from typing import Dict, Any

class StorageEngine:
    def __init__(self, key_path: str = "secret.key", storage_dir: str = "cv_storage"):
        self.storage_dir = storage_dir
        self.key_path = key_path
        
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            
        self.key = self._load_or_create_key()
        self.cipher_suite = Fernet(self.key)

    def _load_or_create_key(self) -> bytes:
        if os.path.exists(self.key_path):
            with open(self.key_path, "rb") as key_file:
                return key_file.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_path, "wb") as key_file:
                key_file.write(key)
            return key

    def save_cv(self, cv_id: str, data: Dict[str, Any]):
        json_data = json.dumps(data, ensure_ascii=False)
        encrypted_data = self.cipher_suite.encrypt(json_data.encode())
        
        path = os.path.join(self.storage_dir, f"{cv_id}.enc")
        with open(path, "wb") as f:
            f.write(encrypted_data)

    def load_cv(self, cv_id: str) -> Dict[str, Any]:
        path = os.path.join(self.storage_dir, f"{cv_id}.enc")
        if not os.path.exists(path):
            return None
            
        with open(path, "rb") as f:
            encrypted_data = f.read()
            
        decrypted_data = self.cipher_suite.decrypt(encrypted_data)
        return json.loads(decrypted_data.decode())

    def list_cvs(self):
        return [f.replace(".enc", "") for f in os.listdir(self.storage_dir) if f.endswith(".enc")]
