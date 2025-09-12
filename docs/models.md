# نماذج البيانات (Data Models)

يحتوي الملف `core/models.py` على تعريفات لنماذج البيانات المختلفة المستخدمة في جميع أنحاء التطبيق. هذه النماذج مبنية باستخدام `dataclasses` من بايثون، مما يوفر طريقة موجزة لتعريف فئات البيانات، وتستخدم أيضًا `dataclasses_json` لتسهيل التسلسل (serialization) وإلغاء التسلسل (deserialization) إلى/من JSON.

## AnalysisMode

تعداد (Enum) يحدد أوضاع التحليل المختلفة التي يمكن للتطبيق العمل بها:

-   `STANDARD`: تحليل قياسي للتبعيات.
-   `DEEP`: تحليل عميق يتضمن فحصًا أمنيًا وتحليلًا للترخيص.
-   `SECURITY`: التركيز على المسح الأمني للتبعيات.
-   `PERFORMANCE`: تحليل أداء استيراد التبعيات.
-   `COMPLIANCE`: تحليل الامتثال للترخيص.
-   `OPTIMIZATION`: تحليل لتحسين التبعيات.
-   `MIGRATION`: تحليل للمساعدة في ترحيل المشروع.

## OutputFormat

تعداد يحدد تنسيقات الإخراج المختلفة التي يمكن للتقرير أن يتخذها:

-   `REQUIREMENTS`: ملف `requirements.txt`.
-   `JSON`: تنسيق JSON.
-   `YAML`: تنسيق YAML.
-   `TOML`: تنسيق TOML.
-   `MARKDOWN`: تنسيق Markdown.
-   `HTML`: تنسيق HTML.
-   `XML`: تنسيق XML.
-   `CSV`: تنسيق CSV.
-   `EXCEL`: تنسيق Excel.
-   `GRAPHVIZ`: تنسيق Graphviz لرسوم بيانية للتبعيات.
-   `PLANTUML`: تنسيق PlantUML لرسوم بيانية للتبعيات.
-   `DASHBOARD`: تنسيق لوحة معلومات تفاعلية.
-   `SQLITE`: قاعدة بيانات SQLite.

## DependencyStatus

تعداد يصف حالة التبعية:

-   `INSTALLED`: مثبتة.
-   `NOT_INSTALLED`: غير مثبتة.
-   `OUTDATED`: قديمة.
-   `VULNERABLE`: تحتوي على ثغرات أمنية.
-   `ERROR`: حدث خطأ أثناء معالجتها.
-   `DEPRECATED`: مهملة.
-   `UNUSED`: غير مستخدمة.
-   `OPTIONAL`: اختيارية.
-   `CONFLICT`: تتعارض مع تبعيات أخرى.
-   `DUPLICATE`: مكررة.

## ImportType

تعداد يحدد أنواع الاستيراد المختلفة المكتشفة في الكود:

-   `STANDARD`: استيراد قياسي (مثل `import os`).
-   `FROM_IMPORT`: استيراد من وحدة نمطية (مثل `from os import path`).
-   `DYNAMIC`: استيراد ديناميكي (مثل `__import__`).
-   `RELATIVE`: استيراد نسبي (مثل `from . import module`).
-   `TRY_EXCEPT`: استيراد داخل كتلة `try-except`.
-   `CONDITIONAL`: استيراد داخل كتلة شرطية (مثل `if sys.version_info > ...`).
-   `RUNTIME`: استيراد يحدث في وقت التشغيل.

## SeverityLevel

تعداد يحدد مستوى خطورة الثغرة الأمنية:

-   `CRITICAL`: حرج.
-   `HIGH`: مرتفع.
-   `MEDIUM`: متوسط.
-   `LOW`: منخفض.
-   `INFO`: معلوماتي.

## SecurityVulnerability

نموذج بيانات يمثل ثغرة أمنية مكتشفة:

-   `cve_id`: معرف CVE للثغرة.
-   `severity`: مستوى الخطورة (`SeverityLevel`).
-   `cvss_score`: درجة CVSS للثغرة.
-   `description`: وصف للثغرة.
-   `affected_versions`: الإصدارات المتأثرة.
-   `fixed_versions`: الإصدارات التي تم إصلاح الثغرة فيها.
-   `references`: قائمة بالروابط المرجعية.
-   `published_date`: تاريخ النشر.
-   `discovered_date`: تاريخ الاكتشاف.
-   `exploit_available`: هل يوجد استغلال متاح.
-   `patch_available`: هل يوجد تصحيح متاح.

## LicenseInfo

نموذج بيانات يمثل معلومات الترخيص:

-   `name`: اسم الترخيص.
-   `spdx_id`: معرف SPDX للترخيص.
-   `osi_approved`: هل الترخيص معتمد من OSI.
-   `risk_level`: مستوى المخاطرة المرتبط بالترخيص.
-   `url`: رابط الترخيص.
-   `compatibility`: قائمة بالتراخيص المتوافقة.
-   `restrictions`: قائمة بالقيود المفروضة بواسطة الترخيص.

## PerformanceMetrics

نموذج بيانات يمثل مقاييس الأداء للتبعية:

-   `import_time`: وقت الاستيراد.
-   `memory_usage`: استخدام الذاكرة.
-   `cpu_usage`: استخدام وحدة المعالجة المركزية.
-   `load_time`: وقت التحميل.
-   `startup_impact`: تأثير على بدء التشغيل.
-   `size_on_disk`: الحجم على القرص.

## DependencyUsage

نموذج بيانات يمثل مكان استخدام التبعية في الكود:

-   `file_path`: مسار الملف الذي تم فيه استخدام التبعية.
-   `line_number`: رقم السطر الذي تم فيه الاستخدام.
-   `context`: سطر الكود الذي يوضح الاستخدام.
-   `import_type`: نوع الاستيراد (`ImportType`).
-   `timestamp`: الطابع الزمني للاستخدام.

## DependencyInfo

نموذج بيانات شامل يمثل معلومات كاملة عن التبعية:

-   `name`: اسم التبعية.
-   `version`: الإصدار المثبت.
-   `latest_version`: أحدث إصدار متاح.
-   `required_version`: الإصدار المطلوب (إذا كان محددًا).
-   `status`: حالة التبعية (`DependencyStatus`).
-   `used_in`: قائمة بـ `DependencyUsage` توضح أماكن استخدام التبعية.
-   `import_types`: مجموعة من `ImportType` لأنواع الاستيراد المختلفة.
-   `error`: أي خطأ حدث أثناء معالجة التبعية.
-   `security_vulnerabilities`: قائمة بـ `SecurityVulnerability` للثغرات الأمنية المكتشفة.
-   `license_info`: معلومات الترخيص (`LicenseInfo`).
-   `homepage`: رابط الصفحة الرئيسية للحزمة.
-   `summary`: ملخص للحزمة.
-   `required`: هل التبعية مطلوبة.
-   `usage_count`: عدد مرات استخدام التبعية.
-   `first_used`: أول مرة تم فيها استخدام التبعية.
-   `last_used`: آخر مرة تم فيها استخدام التبعية.
-   `performance_metrics`: مقاييس الأداء (`PerformanceMetrics`).
-   `deprecated`: هل التبعية مهملة.
-   `alternative_packages`: قائمة بالحزم البديلة المقترحة.
-   `size`: حجم الحزمة على القرص.
-   `download_count`: عدد مرات التنزيل.
-   `maintainers`: قائمة بأسماء القائمين على صيانة الحزمة.
-   `github_stats`: إحصائيات GitHub (نجوم، شوكات، إلخ).
-   `compatibility_issues`: قائمة بمشكلات التوافق.
-   `transitive_dependencies`: قائمة بالتبعيات العابرة.
-   `required_by`: قائمة بالحزم التي تتطلب هذه التبعية.
-   `tags`: قائمة بالوسوم المرتبطة بالحزمة.
-   `confidence_score`: درجة الثقة في معلومات التبعية.

