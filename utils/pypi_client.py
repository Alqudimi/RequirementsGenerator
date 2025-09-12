
import asyncio
import logging
import ssl
import certifi
import urllib.parse
from typing import Dict, List, Optional, Tuple

import aiohttp
import orjson
from bs4 import BeautifulSoup
from async_lru import alru_cache
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from utils.cache_manager import CacheManager

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class AsyncPyPIClient:
    def __init__(self, cache_manager: Optional[CacheManager] = None, max_concurrent: int = 20):
        self.cache_manager = cache_manager or CacheManager()
        self.max_concurrent = max_concurrent
        self.session = None
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())
        
    async def __aenter__(self):
        connector = aiohttp.TCPConnector(limit=self.max_concurrent, ssl=self.ssl_context)
        self.session = aiohttp.ClientSession(
            headers={
                'User-Agent': 'AdvancedPythonDependencyAnalyzer/3.0',
                'Accept': 'application/json',
                'Accept-Encoding': 'gzip, deflate'
            },
            timeout=aiohttp.ClientTimeout(total=60, connect=30, sock_connect=30, sock_read=60),
            connector=connector,
            json_serialize=orjson.dumps
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=2, max=30),
          retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)))
    async def get_package_info(self, package_name: str) -> Optional[Dict]:
        cache_key = f"pypi_info_{package_name}"
        cached = await self.cache_manager.get(cache_key, max_age=86400)
        if cached:
            return cached
        
        try:
            url = f"https://pypi.org/pypi/{package_name}/json"
            async with self.session.get(url) as response:
                if response.status == 404:
                    logger.debug(f"Package {package_name} not found on PyPI")
                    return None
                response.raise_for_status()
                data = await response.json(loads=orjson.loads)
                await self.cache_manager.set(cache_key, data)
                return data
        except Exception as e:
            logger.warning(f"Failed to fetch PyPI info for {package_name}: {e}")
            return None
    
    @alru_cache(maxsize=1000)
    async def get_bulk_package_info(self, package_names: Tuple[str, ...]) -> Dict[str, Optional[Dict]]:
        results = {}
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        async def fetch_with_semaphore(package_name):
            async with semaphore:
                return package_name, await self.get_package_info(package_name)
        
        tasks = [fetch_with_semaphore(name) for name in package_names if name not in results]
        for task in asyncio.as_completed(tasks):
            package_name, result = await task
            results[package_name] = result
        
        return results
    
    async def search_packages(self, query: str, limit: int = 10) -> List[Dict]:
        cache_key = f"pypi_search_{query}_{limit}"
        cached = await self.cache_manager.get(cache_key, max_age=3600)
        if cached:
            return cached
        
        try:
            url = f"https://pypi.org/search/?q={urllib.parse.quote(query)}&page=1"
            async with self.session.get(url) as response:
                response.raise_for_status()
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                results = []
                for item in soup.select('.package-snippet'):
                    name = item.select_one('.package-snippet__name').text.strip()
                    version = item.select_one('.package-snippet__version').text.strip()
                    description = item.select_one('.package-snippet__description').text.strip()
                    
                    results.append({
                        'name': name,
                        'version': version,
                        'description': description
                    })
                
                await self.cache_manager.set(cache_key, results[:limit])
                return results[:limit]
        except Exception as e:
            logger.warning(f"Failed to search PyPI for {query}: {e}")
            return []



