
import asyncio
import logging
from typing import List

from core.models import SecurityVulnerability, SeverityLevel
from utils.cache_manager import CacheManager

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class SecurityScanner:
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.vulnerability_sources = [
            self._check_osv,
            self._check_nvd,
            self._check_snyk,
            self._check_python_security,
            self._check_github_advisory
        ]
    
    async def scan_package(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        cache_key = f"security_{package_name}_{version}"
        cached = await self.cache_manager.get(cache_key, max_age=43200)  # 12 hours
        if cached:
            return cached
        
        vulnerabilities = []
        tasks = [source(package_name, version) for source in self.vulnerability_sources]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, list):
                vulnerabilities.extend(result)
        
        # Sort by severity
        severity_order = {SeverityLevel.CRITICAL: 0, SeverityLevel.HIGH: 1, 
                         SeverityLevel.MEDIUM: 2, SeverityLevel.LOW: 3, 
                         SeverityLevel.INFO: 4}
        vulnerabilities.sort(key=lambda x: (severity_order[x.severity], x.cvss_score or 0), reverse=True)
        
        await self.cache_manager.set(cache_key, vulnerabilities)
        return vulnerabilities
    
    async def _check_osv(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        # Placeholder for OSV API call
        return []
    
    async def _check_nvd(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        # Placeholder for NVD API call
        return []
    
    async def _check_snyk(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        # Placeholder for Snyk API call
        return []
    
    async def _check_python_security(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        # Placeholder for Python Security Advisory Database
        return []
    
    async def _check_github_advisory(self, package_name: str, version: str) -> List[SecurityVulnerability]:
        # Placeholder for GitHub Advisory Database
        return []


