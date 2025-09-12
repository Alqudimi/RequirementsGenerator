
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses_json import dataclass_json


class AnalysisMode(Enum):
    STANDARD = "standard"
    DEEP = "deep"
    SECURITY = "security"
    PERFORMANCE = "performance"
    COMPLIANCE = "compliance"
    OPTIMIZATION = "optimization"
    MIGRATION = "migration"


class OutputFormat(Enum):
    REQUIREMENTS = "requirements"
    JSON = "json"
    YAML = "yaml"
    TOML = "toml"
    MARKDOWN = "markdown"
    HTML = "html"
    XML = "xml"
    CSV = "csv"
    EXCEL = "excel"
    GRAPHVIZ = "graphviz"
    PLANTUML = "plantuml"
    DASHBOARD = "dashboard"
    SQLITE = "sqlite"


class DependencyStatus(Enum):
    INSTALLED = "installed"
    NOT_INSTALLED = "not_installed"
    OUTDATED = "outdated"
    VULNERABLE = "vulnerable"
    ERROR = "error"
    DEPRECATED = "deprecated"
    UNUSED = "unused"
    OPTIONAL = "optional"
    CONFLICT = "conflict"
    DUPLICATE = "duplicate"


class ImportType(Enum):
    STANDARD = "standard"
    FROM_IMPORT = "from_import"
    DYNAMIC = "dynamic"
    RELATIVE = "relative"
    TRY_EXCEPT = "try_except"
    CONDITIONAL = "conditional"
    RUNTIME = "runtime"


class SeverityLevel(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass_json
@dataclass
class SecurityVulnerability:
    cve_id: str
    severity: SeverityLevel
    cvss_score: float
    description: str
    affected_versions: str
    fixed_versions: str
    references: List[str]
    published_date: Optional[datetime] = None
    discovered_date: Optional[datetime] = None
    exploit_available: bool = False
    patch_available: bool = False


@dataclass_json
@dataclass
class LicenseInfo:
    name: str
    spdx_id: str
    osi_approved: bool
    risk_level: str
    url: str
    compatibility: List[str] = field(default_factory=list)
    restrictions: List[str] = field(default_factory=list)


@dataclass_json
@dataclass
class PerformanceMetrics:
    import_time: Optional[float] = None
    memory_usage: Optional[float] = None
    cpu_usage: Optional[float] = None
    load_time: Optional[float] = None
    startup_impact: Optional[float] = None
    size_on_disk: Optional[int] = None


@dataclass_json
@dataclass
class DependencyUsage:
    file_path: str
    line_number: int
    context: str
    import_type: ImportType
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass_json
@dataclass
class DependencyInfo:
    name: str
    version: str
    latest_version: Optional[str] = None
    required_version: Optional[str] = None
    status: DependencyStatus = DependencyStatus.INSTALLED
    used_in: List[DependencyUsage] = field(default_factory=list)
    import_types: set = field(default_factory=set)
    error: Optional[str] = None
    security_vulnerabilities: List[SecurityVulnerability] = field(default_factory=list)
    license_info: Optional[LicenseInfo] = None
    homepage: Optional[str] = None
    summary: Optional[str] = None
    required: bool = True
    usage_count: int = 0
    first_used: Optional[datetime] = None
    last_used: Optional[datetime] = None
    performance_metrics: PerformanceMetrics = field(default_factory=PerformanceMetrics)
    deprecated: bool = False
    alternative_packages: List[str] = field(default_factory=list)
    size: Optional[int] = None
    download_count: Optional[int] = None
    maintainers: List[str] = field(default_factory=list)
    github_stats: Optional[Dict[str, Any]] = None
    compatibility_issues: List[str] = field(default_factory=list)
    transitive_dependencies: List[str] = field(default_factory=list)
    required_by: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    confidence_score: float = 1.0


