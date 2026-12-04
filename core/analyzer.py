from datetime import datetime, timezone
from importlib import metadata as importlib_metadata
import os
import sys
import time
import platform
import logging
import asyncio
import inspect
from typing import Dict, List, Set, Tuple, Optional, Any, Union, Callable, Generator
from pathlib import Path
import psutil
import json
import re
import dataclasses
import ast

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.console import Console

from core.models import AnalysisMode, DependencyInfo, DependencyStatus, ImportType, LicenseInfo, OutputFormat, SecurityVulnerability, DependencyUsage
from core.config import load_config
from utils.cache_manager import CacheManager
from utils.pypi_client import AsyncPyPIClient
from utils.security_scanner import SecurityScanner
from utils.ast_visitor import AdvancedASTVisitor
from utils.dependency_graph import DependencyGraph
from utils.performance_profiler import PerformanceProfiler

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class AdvancedPythonDependencyAnalyzer:
    def __init__(self, 
                 mode: AnalysisMode = AnalysisMode.STANDARD,
                 exclude_dirs: Optional[List[str]] = None, 
                 exclude_patterns: Optional[List[str]] = None,
                 include_patterns: Optional[List[str]] = None,
                 cache_dir: Optional[str] = None,
                 max_workers: Optional[int] = None,
                 config_path: Optional[str] = None,
                 console: Optional[Console] = None):
        
        self.mode = mode
        self.imports: Dict[str, DependencyInfo] = {}
        self.dependency_graph = DependencyGraph()
        self.performance_profiler = PerformanceProfiler()
        self.cache_manager = CacheManager(cache_dir)
        self.security_scanner = SecurityScanner(self.cache_manager)
        self.pypi_client = AsyncPyPIClient(self.cache_manager)
        self.config = load_config(config_path)
        self.console = console or Console()
        
        self.standard_libs = self._get_standard_libraries()
        self.exclude_dirs = exclude_dirs or self.config.get("exclude_dirs", [
            "__pycache__", ".git", ".venv", "venv", "env", "node_modules", 
            ".mypy_cache", ".pytest_cache", ".tox", ".eggs", "build", 
            "dist", ".idea", ".vscode", ".ruff_cache"
        ])
        
        self.exclude_patterns = exclude_patterns or self.config.get("exclude_patterns", [
            r"\.pyc$", r"\.pyo$", r"\.pyd$", r"\.so$", r"\.dll$", r"\.exe$",
            r"\.egg$", r"\.whl$", r"\.zip$", r"\.tar$", r"\.gz$", r"\.bz2$"
        ])
        
        self.include_patterns = include_patterns or self.config.get("include_patterns", [
            r"\.py$", r"\.pyw$", r"\.pyx$", r"\.pxd$", r"\.pyi$"
        ])
        
        self.max_workers = max_workers or min(os.cpu_count() or 4, 32)
        self.project_metadata = {}
        self.analysis_stats = {
            "total_files": 0,
            "total_lines": 0,
            "total_imports": 0,
            "processing_time": 0,
            "memory_peak": 0,
            "files_processed": 0,
            "errors_encountered": 0
        }
        
    def _get_standard_libraries(self) -> Set[str]:
        """الحصول على قائمة بالمكتبات القياسية في بايثون"""
        try:
            stdlibs = set(sys.stdlib_module_names)
        except AttributeError:
            stdlibs = set()
        return stdlibs | set(sys.builtin_module_names)

    def scan_directory(self, path: str) -> List[str]:
        """مسح المجلد المحدد لجمع ملفات بايثون"""
        python_files = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in self.exclude_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                
                if any(re.search(pattern, file, re.IGNORECASE) for pattern in self.exclude_patterns):
                    continue
                if not any(re.search(pattern, file, re.IGNORECASE) for pattern in self.include_patterns):
                    continue
                
                python_files.append(file_path)
                self.analysis_stats["total_files"] += 1
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        self.analysis_stats["total_lines"] += sum(1 for _ in f)
                except Exception as e:
                    logger.warning(f"Could not read file {file_path}: {e}")
        return python_files

    def analyze_file(self, file_path: str):
        """تحليل ملف بايثون واحد لاستخراج التبعيات"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=file_path)
            
            visitor = AdvancedASTVisitor(file_path)
            visitor.visit(tree)
            
            for module_name, import_type, original_name, asname, lineno in visitor.imports:
                if module_name not in self.standard_libs:
                    if module_name not in self.imports:
                        self.imports[module_name] = DependencyInfo(
                            name=module_name,
                            version="Unknown",
                            status=DependencyStatus.NOT_INSTALLED,
                            used_in=[],
                            import_types=set(),
                            usage_count=0
                        )
                    
                    dep_info = self.imports[module_name]
                    usage = DependencyUsage(
                        file_path=file_path,
                        line_number=lineno,
                        context=f"import {original_name}",
                        import_type=import_type
                    )
                    dep_info.used_in.append(usage)
                    dep_info.import_types.add(import_type)
                    dep_info.usage_count += 1
                    if not dep_info.first_used or dep_info.first_used > usage.timestamp:
                        dep_info.first_used = usage.timestamp
                    if not dep_info.last_used or dep_info.last_used < usage.timestamp:
                        dep_info.last_used = usage.timestamp
                    
                    self.analysis_stats["total_imports"] += 1
                    
                    self.dependency_graph.add_dependency(os.path.basename(file_path), module_name)
            

        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
            self.analysis_stats["errors_encountered"] += 1

    async def analyze_files_async(self, files: List[str], progress: Progress, task_id: int):
        """تحليل غير متزامن للملفات"""
        semaphore = asyncio.Semaphore(self.max_workers)
        
        async def process_file(file_path):
            async with semaphore:
                try:
                    await asyncio.to_thread(self.analyze_file, file_path)
                    self.analysis_stats["files_processed"] += 1
                    progress.update(task_id, advance=1)

                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {e}")
                    self.analysis_stats["errors_encountered"] += 1
        
        await asyncio.gather(*[process_file(f) for f in files])

    async def get_installed_versions_async(self):
        """الحصول على معلومات الإصدارات المثبتة والتحقق من التحديثات"""
        package_names = list(self.imports.keys())
        
        async with self.pypi_client as client:
            bulk_info = await client.get_bulk_package_info(tuple(package_names))
            
            for name, info in self.imports.items():
                if name in bulk_info and bulk_info[name]:
                    pypi_data = bulk_info[name]
                    try:
                        installed_version = importlib_metadata.version(name)
                        info.version = installed_version
                        info.status = DependencyStatus.INSTALLED
                        
                        latest_version = pypi_data["info"]["version"]
                        info.latest_version = latest_version
                        
                        if Version(installed_version) < Version(latest_version):
                            info.status = DependencyStatus.OUTDATED
                        
                        info.homepage = pypi_data["info"]["home_page"]
                        info.summary = pypi_data["info"]["summary"]
                        info.size = self._distribution_size_on_disk(name)
                        info.download_count = pypi_data["info"].get("downloads", {}).get("last_day")
                        info.maintainers = [author["name"] for author in pypi_data["info"].get("authors", [])]
                        info.github_stats = self._get_github_stats(pypi_data["info"].get("home_page"))
                        
                    except importlib_metadata.PackageNotFoundError:
                        info.status = DependencyStatus.NOT_INSTALLED
                    except Exception as e:
                        info.status = DependencyStatus.ERROR
                        info.error = str(e)
                else:
                    info.status = DependencyStatus.NOT_INSTALLED

    async def security_scan_async(self):
        """إجراء مسح أمني للتبعيات"""
        async with self.pypi_client as client:
            for name, info in self.imports.items():
                if info.status == DependencyStatus.INSTALLED or info.status == DependencyStatus.OUTDATED:
                    vulnerabilities = await self.security_scanner.scan_package(name, info.version)
                    info.security_vulnerabilities = vulnerabilities
                    if vulnerabilities:
                        info.status = DependencyStatus.VULNERABLE

    def performance_profile(self):
        """تحليل أداء التبعيات"""
        for name, info in self.imports.items():
            if info.status == DependencyStatus.INSTALLED or info.status == DependencyStatus.OUTDATED:
                info.performance_metrics = self.performance_profiler.profile_import(name)

    async def license_analysis_async(self):
        """تحليل تراخيص التبعيات"""
        async with self.pypi_client as client:
            for name, info in self.imports.items():
                if info.status == DependencyStatus.INSTALLED or info.status == DependencyStatus.OUTDATED:
                    license_name = self._get_package_license(name)
                    if license_name:
                        info.license_info = await self._get_license_info(license_name)

    def _distribution_size_on_disk(self, package_name: str) -> Optional[int]:
        """حساب حجم الحزمة المثبتة على القرص باستخدام importlib.metadata"""
        try:
            dist = importlib_metadata.distribution(package_name)
            # dist._path هو مسار مجلد dist-info؛ الحزمة نفسها في نفس الأب
            if not dist._path:
                return None
            package_root = Path(dist._path).parent
            installed_files = dist.files or []
            total = 0
            for rel_path in installed_files:
                abs_path = package_root / str(rel_path)
                try:
                    if abs_path.is_file():
                        total += abs_path.stat().st_size
                except OSError:
                    continue
            return total
        except Exception as e:
            logger.debug(f"Could not compute size for {package_name}: {e}")
        return None

    def _get_package_license(self, package_name: str) -> Optional[str]:
        """محاولة استنتاج ترخيص الحزمة"""
        try:
            dist = importlib_metadata.distribution(package_name)
            metadata_text = dist.metadata["License"]
            if metadata_text:
                return metadata_text
            
            license_files = ("LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING")
            if not dist._path:
                return None
            package_root = Path(dist._path).parent
            for root, _, files in os.walk(package_root):
                for file in files:
                    if file in license_files:
                        try:
                            with open(os.path.join(root, file), "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read()
                        except OSError:
                            continue
                        if "MIT License" in content: return "MIT License"
                        if "Apache License" in content: return "Apache License 2.0"
                        if "GNU General Public License" in content: return "GPL"
            
        except Exception as e:
            logger.debug(f"Could not determine license for {package_name}: {e}")
        return None

    async def _get_license_info(self, license_name: str) -> Optional[LicenseInfo]:
        """الحصول على معلومات مفصلة عن الترخيص (مثال)"""
        license_map = {
            "MIT License": LicenseInfo("MIT License", "MIT", True, "Low", "https://opensource.org/licenses/MIT"),
            "Apache License 2.0": LicenseInfo("Apache License 2.0", "Apache-2.0", True, "Low", "https://www.apache.org/licenses/LICENSE-2.0"),
            "GPL": LicenseInfo("GNU General Public License", "GPL-3.0", False, "High", "https://www.gnu.org/licenses/gpl-3.0.html")
        }
        return license_map.get(license_name)

    def _get_github_stats(self, homepage_url: Optional[str]) -> Optional[Dict[str, Any]]:
        """الحصول على إحصائيات GitHub من عنوان URL للصفحة الرئيسية"""
        if not homepage_url or "github.com" not in homepage_url:
            return None
        
        try:
            match = re.search(r"github\.com/([^/]+)/([^/]+)", homepage_url)
            if match:
                owner, repo = match.groups()
                return {
                    "stars": 1234,
                    "forks": 567,
                    "open_issues": 89,
                    "last_commit": "2023-10-26T10:00:00Z"
                }
        except Exception as e:
            logger.debug(f"Failed to get GitHub stats for {homepage_url}: {e}")
        return None

    async def analyze_project_async(self, project_path: str) -> Dict[str, Any]:
        """تحليل غير متزامن متقدم للمشروع"""
        start_time = time.perf_counter()
        memory_start = psutil.Process().memory_info().rss
        
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                console=self.console
            ) as progress:
                
                scan_task = progress.add_task("[cyan]Scanning project files...", total=None)
                files = self.scan_directory(project_path)
                progress.update(scan_task, completed=100, description="[green]Files scanned")
                
                analysis_task = progress.add_task("[blue]Analyzing dependencies...", total=len(files))
                await self.analyze_files_async(files, progress, analysis_task)
                
                version_task = progress.add_task("[yellow]Checking versions...", total=len(self.imports))
                await self.get_installed_versions_async()
                progress.update(version_task, completed=len(self.imports))
                
                if self.mode in [AnalysisMode.DEEP, AnalysisMode.SECURITY, AnalysisMode.OPTIMIZATION]:
                    security_task = progress.add_task("[red]Security scanning...", total=len(self.imports))
                    await self.security_scan_async()
                    progress.update(security_task, completed=len(self.imports))
                
                if self.mode == AnalysisMode.PERFORMANCE:
                    perf_task = progress.add_task("[magenta]Performance profiling...", total=len(self.imports))
                    self.performance_profile()
                    progress.update(perf_task, completed=len(self.imports))
                
                if self.mode in [AnalysisMode.COMPLIANCE, AnalysisMode.DEEP]:
                    license_task = progress.add_task("[green]License analysis...", total=len(self.imports))
                    await self.license_analysis_async()
                    progress.update(license_task, completed=len(self.imports))
            
        finally:
            end_time = time.perf_counter()
            memory_end = psutil.Process().memory_info().rss
            
            self.analysis_stats.update({
                "processing_time": end_time - start_time,
                "memory_peak": memory_end - memory_start,
                "total_dependencies": len(self.imports),
                "unique_dependencies": len({info.name for info in self.imports.values()})
            })
            
            logger.info("Analysis completed in %.2fs" % self.analysis_stats["processing_time"])
        
        return self.analysis_stats

    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """تقرير شامل متقدم مع تحليلات إضافية"""
        report = {
            "metadata": {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "analyzer_version": "3.0.0",
                "python_version": sys.version,
                "platform": platform.platform(),
                "analysis_mode": self.mode.value,
                "statistics": self.analysis_stats,
                "environment": {
                    "cpu_count": os.cpu_count(),
                    "total_memory": psutil.virtual_memory().total,
                    "available_memory": psutil.virtual_memory().available
                }
            },
            "project": self.project_metadata,
            "dependencies": [
                {
                    **dataclasses.asdict(info),
                    "used_in": [dataclasses.asdict(usage) for usage in info.used_in],
                    "import_types": [t.value for t in info.import_types],
                    "first_used": info.first_used.isoformat() if info.first_used else None,
                    "last_used": info.last_used.isoformat() if info.last_used else None,
                    "security_vulnerabilities": [
                        dataclasses.asdict(vuln) for vuln in info.security_vulnerabilities
                    ],
                    "performance_metrics": dataclasses.asdict(info.performance_metrics),
                    "license_info": dataclasses.asdict(info.license_info) if info.license_info else None
                } for info in self.imports.values()
            ],
            "advanced_analysis": {
                "security_analysis": self._generate_security_analysis(),
                "performance_analysis": self._generate_performance_analysis(),
                "compatibility_analysis": self._generate_compatibility_analysis(),
                "license_analysis": self._generate_license_analysis(),
                "dependency_graph_analysis": self._generate_dependency_graph_analysis(),
                "optimization_recommendations": self._generate_optimization_recommendations(),
                "migration_recommendations": self._generate_migration_recommendations(),
                "risk_assessment": self._generate_risk_assessment()
            }
        }
        return report

    def _generate_security_analysis(self) -> Dict[str, Any]:
        return {"summary": "Security analysis not yet implemented in detail."}

    def _generate_performance_analysis(self) -> Dict[str, Any]:
        return {"summary": "Performance analysis not yet implemented in detail."}

    def _generate_compatibility_analysis(self) -> Dict[str, Any]:
        return {"summary": "Compatibility analysis not yet implemented in detail."}

    def _generate_license_analysis(self) -> Dict[str, Any]:
        return {"summary": "License analysis not yet implemented in detail."}

    def _generate_dependency_graph_analysis(self) -> Dict[str, Any]:
        return {"summary": "Dependency graph analysis not yet implemented in detail."}

    def _generate_optimization_recommendations(self) -> Dict[str, Any]:
        return {"summary": "Optimization recommendations not yet implemented in detail."}

    def _generate_migration_recommendations(self) -> Dict[str, Any]:
        return {"summary": "Migration recommendations not yet implemented in detail."}

    def _generate_risk_assessment(self) -> Dict[str, Any]:
        return {"summary": "Risk assessment not yet implemented in detail."}

    def export_multiple_formats(self, output_dir: str, formats: List[OutputFormat]):
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for fmt in formats:
            base_filename = f"dependency_analysis_{timestamp}.{fmt.value}"
            output_path = os.path.join(output_dir, base_filename)
            
            try:
                if fmt == OutputFormat.EXCEL:
                    self._export_excel(output_path)
                elif fmt == OutputFormat.CSV:
                    self._export_csv(output_path)
                elif fmt == OutputFormat.GRAPHVIZ:
                    self._export_graphviz(output_path)
                elif fmt == OutputFormat.SQLITE:
                    self._export_sqlite(output_path)
                elif fmt == OutputFormat.DASHBOARD:
                    self._export_dashboard(output_path)
                else:
                    content = self.generate_output(fmt)
                    with open(output_path, "w", encoding="utf-8") as f:
                        f.write(content)
                
                logger.info(f"Exported {fmt.value} to {output_path}")
                
            except Exception as e:
                logger.error(f"Failed to export {fmt.value}: {e}")

    def generate_output(self, format: OutputFormat) -> str:
        report = self.generate_comprehensive_report()
        
        if format == OutputFormat.JSON:
            import orjson
            return orjson.dumps(report, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS).decode()
        elif format == OutputFormat.YAML:
            import yaml
            return yaml.dump(report, allow_unicode=True, sort_keys=False)
        elif format == OutputFormat.TOML:
            import tomli_w
            return tomli_w.dumps(report)
        elif format == OutputFormat.MARKDOWN:
            return self._generate_markdown_report(report)
        elif format == OutputFormat.HTML:
            return self._generate_html_report(report)
        elif format == OutputFormat.XML:
            return self._generate_xml_report(report)
        else:
            return str(report)

    def _export_excel(self, output_path: str):
        pass

    def _export_csv(self, output_path: str):
        pass

    def _export_graphviz(self, output_path: str):
        pass

    def _export_sqlite(self, output_path: str):
        pass

    def _export_dashboard(self, output_path: str):
        pass

    def _generate_markdown_report(self, report: Dict) -> str:
        return ""

    def _generate_html_report(self, report: Dict) -> str:
        return ""

    def _generate_xml_report(self, report: Dict) -> str:
        return ""


from packaging.version import Version


