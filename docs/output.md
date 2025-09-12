# مخرجات التحليل (Output)

يحتوي المجلد `output/` على المكونات المسؤولة عن تجميع نتائج التحليل وتصديرها بأشكال مختلفة. هذا يضمن أن المستخدمين يمكنهم الحصول على التقارير بالتنسيق الذي يناسب احتياجاتهم.

## `report_generator.py`

مسؤول عن تجميع نتائج التحليل وتوليد تقارير شاملة بناءً على البيانات التي تم جمعها بواسطة المحلل.

### الفئة `ReportGenerator`

```python
class ReportGenerator:
    def __init__(self, analyzer_results: Dict[str, Any], console: Console):
        # ...
```

-   **`__init__(self, analyzer_results: Dict[str, Any], console: Console)`**: يقوم بتهيئة مولد التقرير بنتائج التحليل وكائن `rich.console.Console`.
-   **`generate_report(self, output_format: OutputFormat) -> str`**: يولد التقرير بالتنسيق المحدد. يستخدم `FormatExporters` لتصدير البيانات.

## `format_exporters.py`

يوفر وظائف لتصدير بيانات التحليل إلى تنسيقات مختلفة. هذه الوظائف هي المسؤولة عن تحويل كائنات البيانات إلى تمثيلات نصية أو ملفات بتنسيقات محددة.

### الفئة `FormatExporters`

```python
class FormatExporters:
    @staticmethod
    def export_to_json(data: Dict[str, Any]) -> str:
        # ...

    @staticmethod
    def export_to_markdown(data: Dict[str, Any]) -> str:
        # ...

    @staticmethod
    def export_to_html(data: Dict[str, Any]) -> str:
        # ...

    @staticmethod
    def export_to_requirements_txt(data: Dict[str, Any]) -> str:
        # ...

    # ... والمزيد من وظائف التصدير لتنسيقات أخرى
```

-   **`export_to_json(data: Dict[str, Any]) -> str`**: يحول بيانات التحليل إلى سلسلة JSON.
-   **`export_to_markdown(data: Dict[str, Any]) -> str`**: يحول بيانات التحليل إلى تنسيق Markdown.
-   **`export_to_html(data: Dict[str, Any]) -> str`**: يحول بيانات التحليل إلى تنسيق HTML، باستخدام القوالب المحددة في `html_templates.py`.
-   **`export_to_requirements_txt(data: Dict[str, Any]) -> str`**: يولد ملف `requirements.txt` من التبعيات المكتشفة.

## `html_templates.py`

يحتوي هذا الملف على قوالب HTML المستخدمة لتوليد التقارير بتنسيق HTML. يتم استخدام هذه القوالب بواسطة `FormatExporters` لإنشاء مخرجات HTML منسقة وجذابة بصريًا.

