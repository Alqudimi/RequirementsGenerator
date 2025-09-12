# الأدوات المساعدة (Utilities)

يحتوي المجلد `utils/` على مجموعة من الأدوات المساعدة والوظائف العامة التي تدعم عملية تحليل التبعيات. تم تصميم هذه الأدوات لتكون قابلة لإعادة الاستخدام وتخدم أغراضًا محددة.

## `cache_manager.py`

يدير هذا الملف التخزين المؤقت للبيانات المسترجعة من مصادر خارجية، مثل PyPI. الهدف هو تقليل طلبات الشبكة المتكررة وتحسين أداء التطبيق عن طريق تخزين النتائج مؤقتًا.

### الفئة `CacheManager`

```python
class CacheManager:
    def __init__(self, cache_dir: Optional[str] = None):
        # ...
```

-   **`__init__(self, cache_dir: Optional[str] = None)`**: يقوم بتهيئة مدير التخزين المؤقت. إذا لم يتم تحديد `cache_dir`، فسيتم استخدام دليل افتراضي.
-   **`get(self, key: str) -> Optional[Any]`**: يسترد قيمة من ذاكرة التخزين المؤقت باستخدام مفتاح محدد. يعيد `None` إذا لم يتم العثور على المفتاح.
-   **`set(self, key: str, value: Any, ttl: int = 3600)`**: يخزن قيمة في ذاكرة التخزين المؤقت بمفتاح محدد ووقت انتهاء صلاحية (TTL) اختياري بالثواني.
-   **`delete(self, key: str)`**: يحذف إدخالًا من ذاكرة التخزين المؤقت.
-   **`clear(self)`**: يمسح جميع الإدخالات من ذاكرة التخزين المؤقت.

## `pypi_client.py`

يوفر هذا الملف عميلًا غير متزامن للتفاعل مع واجهة برمجة تطبيقات PyPI (Python Package Index) لاسترداد معلومات الحزمة. يستخدم `aiohttp` لإجراء طلبات HTTP غير متزامنة.

### الفئة `AsyncPyPIClient`

```python
class AsyncPyPIClient:
    def __init__(self, cache_manager: CacheManager):
        # ...
```

-   **`__init__(self, cache_manager: CacheManager)`**: يقوم بتهيئة العميل باستخدام `CacheManager` لتخزين استجابات PyPI مؤقتًا.
-   **`get_package_info(self, package_name: str) -> Optional[Dict[str, Any]]`**: يسترد معلومات حول حزمة معينة من PyPI. يستخدم ذاكرة التخزين المؤقت لتقليل الطلبات المتكررة.
-   **`get_bulk_package_info(self, package_names: Tuple[str, ...]) -> Dict[str, Optional[Dict[str, Any]]]`**: يسترد معلومات حول حزم متعددة من PyPI بكفاءة.

## `security_scanner.py`

يقوم هذا الملف بإجراء عمليات مسح أمنية للتبعيات المكتشفة لتحديد الثغرات الأمنية المحتملة. يمكنه التكامل مع قواعد بيانات الثغرات الأمنية الخارجية (مثل OSV.dev أو NVD).

### الفئة `SecurityScanner`

```python
class SecurityScanner:
    def __init__(self, cache_manager: CacheManager):
        # ...
```

-   **`__init__(self, cache_manager: CacheManager)`**: يقوم بتهيئة الماسح الضوئي الأمني باستخدام `CacheManager`.
-   **`scan_package(self, package_name: str, version: str) -> List[SecurityVulnerability]`**: يقوم بمسح حزمة معينة وإصدارها بحثًا عن الثغرات الأمنية المعروفة. يعيد قائمة بكائنات `SecurityVulnerability`.

## `ast_visitor.py`

يحتوي هذا الملف على `AdvancedASTVisitor`، وهي فئة مخصصة ترث من `ast.NodeVisitor`. تُستخدم هذه الفئة لتحليل شجرة بناء الجملة المجردة (AST) لملفات بايثون واستخراج معلومات مفصلة حول الاستيرادات وأنواعها.

### الفئة `AdvancedASTVisitor`

```python
class AdvancedASTVisitor(ast.NodeVisitor):
    def __init__(self, file_path: str):
        # ...
```

-   **`__init__(self, file_path: str)`**: يقوم بتهيئة الزائر بمسار الملف الذي يتم تحليله.
-   **`visit_Import(self, node)`**: يعالج عبارات `import` القياسية.
-   **`visit_ImportFrom(self, node)`**: يعالج عبارات `from ... import ...`.
-   **`visit_Call(self, node)`**: يكتشف الاستيرادات الديناميكية (مثل `__import__` أو `importlib.import_module`).
-   **`visit_Try(self, node)`**: يكتشف الاستيرادات داخل كتل `try-except`.
-   **`visit_If(self, node)`**: يكتشف الاستيرادات الشرطية داخل كتل `if`.
-   **`imports`**: مجموعة تحتوي على معلومات الاستيراد المكتشفة (اسم الوحدة، نوع الاستيراد، الاسم الأصلي، الاسم المستعار، رقم السطر).

## `dependency_graph.py`

يبني هذا الملف ويمثل الرسم البياني للتبعيات للمشروع، مما يساعد على تصور العلاقات بين الوحدات النمطية والتبعيات. يستخدم مكتبة `networkx` لإنشاء الرسوم البيانية.

### الفئة `DependencyGraph`

```python
class DependencyGraph:
    def __init__(self):
        # ...
```

-   **`__init__(self)`**: يقوم بتهيئة كائن الرسم البياني.
-   **`add_dependency(self, source: str, target: str)`**: يضيف تبعية من عقدة مصدر إلى عقدة هدف.
-   **`to_json(self) -> str`**: يحول الرسم البياني إلى تنسيق JSON.
-   **`to_dot(self) -> str`**: يحول الرسم البياني إلى تنسيق DOT (Graphviz).

## `performance_profiler.py`

يقوم هذا الملف بتحليل أداء استيراد الحزم، وقياس الوقت المستغرق واستهلاك الذاكرة عند استيراد الوحدات النمطية.

### الفئة `PerformanceProfiler`

```python
class PerformanceProfiler:
    def __init__(self):
        # ...
```

-   **`__init__(self)`**: يقوم بتهيئة محلل الأداء.
-   **`profile_import(self, package_name: str) -> PerformanceMetrics`**: يقوم بتحليل أداء استيراد حزمة معينة ويعيد كائن `PerformanceMetrics` يحتوي على وقت الاستيراد، استخدام الذاكرة، إلخ.

