
import os
import tempfile
import hashlib
import time
from pathlib import Path
from typing import Optional, Any
import pickle
import asyncio
import aiofiles
import logging

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
from cachetools import TTLCache, cached

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class CacheManager:
    def __init__(self, cache_dir: Optional[str] = None, max_size: int = 10000, ttl: int = 86400):
        self.cache_dir = cache_dir or os.path.join(tempfile.gettempdir(), 'py_dep_analyzer_cache')
        os.makedirs(self.cache_dir, exist_ok=True)
        self.memory_cache = TTLCache(maxsize=max_size, ttl=ttl)
        self.disk_cache_enabled = True
        self.encryption_key = self._generate_encryption_key()
        
    def _generate_encryption_key(self) -> bytes:
        """إنشاء مفتاح تشفير للملفات المخبأة"""
        salt = b'advanced_dependency_analyzer_salt'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(b'master_password'))
    
    def _get_cache_key(self, key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()
    
    @cached(cache=TTLCache(maxsize=10000, ttl=86400))
    def get_memory(self, key: str) -> Optional[Any]:
        return self.memory_cache.get(key)
    
    def set_memory(self, key: str, value: Any):
        self.memory_cache[key] = value
    
    async def get_disk(self, key: str, max_age: int = 86400) -> Optional[Any]:
        if not self.disk_cache_enabled:
            return None
            
        cache_file = os.path.join(self.cache_dir, self._get_cache_key(key))
        if os.path.exists(cache_file):
            if time.time() - os.path.getmtime(cache_file) < max_age:
                try:
                    fernet = Fernet(self.encryption_key)
                    async with aiofiles.open(cache_file, 'rb') as f:
                        encrypted_data = await f.read()
                    decrypted_data = fernet.decrypt(encrypted_data)
                    return pickle.loads(decrypted_data)
                except Exception as e:
                    logger.warning(f"Failed to read cache file {cache_file}: {e}")
                    return None
        return None
    
    async def set_disk(self, key: str, value: Any):
        if not self.disk_cache_enabled:
            return
            
        cache_file = os.path.join(self.cache_dir, self._get_cache_key(key))
        try:
            fernet = Fernet(self.encryption_key)
            serialized_data = pickle.dumps(value)
            encrypted_data = fernet.encrypt(serialized_data)
            async with aiofiles.open(cache_file, 'wb') as f:
                await f.write(encrypted_data)
        except Exception as e:
            logger.warning(f"Failed to write cache file {cache_file}: {e}")
    
    async def get(self, key: str, max_age: int = 86400) -> Optional[Any]:
        # Try memory cache first
        cached = self.get_memory(key)
        if cached is not None:
            return cached
        
        # Then try disk cache
        cached = await self.get_disk(key, max_age)
        if cached is not None:
            self.set_memory(key, cached)
            return cached
        
        return None
    
    async def set(self, key: str, value: Any):
        self.set_memory(key, value)
        await self.set_disk(key, value)
    
    def clear(self):
        self.memory_cache.clear()
        for file in Path(self.cache_dir).glob('*'):
            try:
                file.unlink()
            except:
                pass
    
    def disable_disk_cache(self):
        self.disk_cache_enabled = False
    
    def enable_disk_cache(self):
        self.disk_cache_enabled = True



