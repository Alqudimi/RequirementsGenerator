# المحلل الرئيسي (Analyzer)

يحتوي الملف `core/analyzer.py` على الفئة الرئيسية `AdvancedPythonDependencyAnalyzer` التي تقوم بتنفيذ المنطق الأساسي لتحليل تبعيات بايثون. هذه الفئة هي قلب التطبيق، حيث تنسق جميع عمليات المسح، التحليل، جمع المعلومات، ومعالجة البيانات.

## الفئة `AdvancedPythonDependencyAnalyzer`

```python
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
        # ... (تفاصيل التنفيذ)
```

### المعاملات (Parameters)

-   `mode` (`AnalysisMode`): وضع التحليل الذي سيتم استخدامه (افتراضي: `STANDARD`).
-   `exclude_dirs` (`List[str]`, اختياري): قائمة بأسماء الدلائل التي يجب استبعادها من المسح.
-   `exclude_patterns` (`List[str]`, اختياري): قائمة بأنماط regex للملفات التي يجب استبعادها من التحليل.
-   `include_patterns` (`List[str]`, اختياري): قائمة بأنماط regex للملفات التي يجب تضمينها في التحليل.
-   `cache_dir` (`str`, اختياري): مسار دليل التخزين المؤقت.
-   `max_workers` (`int`, اختياري): الحد الأقصى لعدد العمال للعمليات المتوازية.
-   `config_path` (`str`, اختياري): مسار ملف التكوين.
-   `console` (`Console`, اختياري): كائن `rich.console.Console` للتحكم في الإخراج.

### الخصائص (Attributes)

-   `imports` (`Dict[str, DependencyInfo]`): قاموس يحتوي على معلومات التبعيات المكتشفة.
-   `dependency_graph` (`DependencyGraph`): كائن لإدارة الرسم البياني للتبعيات.
-   `performance_profiler` (`PerformanceProfiler`): كائن لتحليل الأداء.
-   `cache_manager` (`CacheManager`): كائن لإدارة التخزين المؤقت.
-   `security_scanner` (`SecurityScanner`): كائن لإجراء المسح الأمني.
-   `pypi_client` (`AsyncPyPIClient`): عميل للتفاعل مع PyPI.
-   `config` (`Dict[str, Any]`): إعدادات التكوين المحملة.
-   `standard_libs` (`Set[str]`): مجموعة من أسماء المكتبات القياسية في بايثون.
-   `project_metadata` (`Dict[str, Any]`): بيانات وصفية للمشروع.
-   `analysis_stats` (`Dict[str, Any]`): إحصائيات حول عملية التحليل (مثل عدد الملفات المعالجة، الأخطاء، وقت المعالجة، إلخ).

### الوظائف الرئيسية (Core Methods)

#### `_get_standard_libraries()`

```python
def _get_standard_libraries(self) -> Set[str]:
    # ...
```

وظيفة مساعدة للحصول على قائمة بأسماء المكتبات القياسية المضمنة في بايثون.

#### `scan_directory(self, path: str) -> List[str]`

```python
def scan_directory(self, path: str) -> List[str]:
    # ...
```

تقوم بمسح الدليل المحدد لجمع جميع ملفات بايثون بناءً على قواعد الاستبعاد والتضمين المحددة في التكوين.

#### `analyze_file(self, file_path: str)`

```python
def analyze_file(self, file_path: str):
    # ...
```

تحلل ملف بايثون واحد لاستخراج معلومات التبعيات (مثل أسماء الوحدات المستوردة، نوع الاستيراد، رقم السطر) باستخدام `AdvancedASTVisitor`.

#### `analyze_files_async(self, files: List[str], progress: Progress, task_id: int)`

```python
async def analyze_files_async(self, files: List[str], progress: Progress, task_id: int):
    # ...
```

تقوم بتحليل مجموعة من الملفات بشكل غير متزامن باستخدام `asyncio` و `semaphore` للتحكم في عدد العمليات المتوازية. تقوم بتحديث شريط التقدم أثناء المعالجة.

#### `get_installed_versions_async()`

```python
async def get_installed_versions_async(self):
    # ...
```

تسترد معلومات الإصدارات المثبتة للتبعيات المكتشفة وتتحقق مما إذا كانت هناك إصدارات أحدث متاحة على PyPI. تقوم أيضًا بجمع معلومات إضافية مثل الصفحة الرئيسية، الملخص، الحجم، وعدد التنزيلات.

#### `security_scan_async()`

```python
async def security_scan_async(self):
    # ...
```

تجري مسحًا أمنيًا للتبعيات المكتشفة باستخدام `SecurityScanner` لتحديد أي ثغرات أمنية معروفة.

#### `performance_profile()`

```python
def performance_profile(self):
    # ...
```

تحلل أداء استيراد كل تبعية، وقياس وقت الاستيراد واستهلاك الذاكرة.

#### `license_analysis_async()`

```python
async def license_analysis_async(self):
    # ...
```

تقوم بتحليل معلومات الترخيص للتبعيات المكتشفة.

#### `_get_package_license(self, package_name: str) -> Optional[str]`

```python
def _get_package_license(self, package_name: str) -> Optional[str]:
    # ...
```

وظيفة مساعدة لمحاولة استنتاج ترخيص حزمة بايثون من بياناتها الوصفية أو ملفات الترخيص.

#### `_get_license_info(self, license_name: str) -> Optional[LicenseInfo]`

```python
async def _get_license_info(self, license_name: str) -> Optional[LicenseInfo]:
    # ...
```

وظيفة مساعدة للحصول على معلومات مفصلة عن الترخيص (مثال).

#### `_get_github_stats(self, homepage_url: Optional[str]) -> Optional[Dict[str, Any]]`

```python
def _get_github_stats(self, homepage_url: Optional[str]) -> Optional[Dict[str, Any]]:
    # ...
```

وظيفة مساعدة لمحاولة استرداد إحصائيات GitHub (مثل النجوم، الشوكات، المشكلات المفتوحة) من عنوان URL للصفحة الرئيسية للحزمة.

#### `analyze_project_async(self, project_path: str) -> Dict[str, Any]`

```python
async def analyze_project_async(self, project_path: str) -> Dict[str, Any]:
    # ...
```

المنسق الرئيسي لعملية التحليل بأكملها. تقوم هذه الوظيفة بتشغيل جميع الخطوات الفرعية (مسح الملفات، تحليل التبعيات، التحقق من الإصدارات، المسح الأمني، تحليل الأداء، تحليل الترخيص) بشكل متسلسل، وتستخدم `rich.progress` لعرض التقدم للمستخدم. في النهاية، تقوم بجمع وإرجاع إحصائيات التحليل والبيانات الوصفية للمشروع.

