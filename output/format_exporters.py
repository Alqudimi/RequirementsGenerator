
import os
import pandas as pd
import sqlite3
import logging
import orjson
import yaml
import tomli_w
import xml.etree.ElementTree as ET
from xml.dom import minidom

from typing import Any, Dict, List

from core.models import OutputFormat

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class FormatExporters:
    def __init__(self, analyzer_instance, report_generator_instance):
        self.analyzer = analyzer_instance
        self.report_generator = report_generator_instance

    def export_multiple_formats(self, output_dir: str, formats: List[OutputFormat]):
        """تصدير بتنسيقات متعددة مع معالجة متقدمة"""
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
        """إنشاء المخرجات بتنسيقات مختلفة"""
        report = self.report_generator.generate_comprehensive_report()
        
        if format == OutputFormat.JSON:
            return orjson.dumps(report, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS).decode()
        elif format == OutputFormat.YAML:
            return yaml.dump(report, allow_unicode=True, sort_keys=False)
        elif format == OutputFormat.TOML:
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
        """تصدير إلى Excel مع أوراق متعددة وتحليلات متقدمة"""
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # ورقة التبعيات الرئيسية
            deps_data = []
            for info in self.analyzer.imports.values():
                deps_data.append({
                    'Name': info.name,
                    'Version': info.version,
                    'Latest Version': info.latest_version,
                    'Status': info.status.value,
                    'Usage Count': info.usage_count,
                    'Security Issues': len(info.security_vulnerabilities),
                    'License': info.license_info.name if info.license_info else 'Unknown',
                    'License Risk': info.license_info.risk_level if info.license_info else 'Unknown',
                    'Deprecated': info.deprecated,
                    'Performance Impact': info.performance_metrics.startup_impact or 0,
                    'Size (KB)': (info.size or 0) / 1024 if info.size else 0
                })
            
            df_deps = pd.DataFrame(deps_data)
            df_deps.to_excel(writer, sheet_name='Dependencies', index=False)
            
            # ورقة الثغرات الأمنية
            vuln_data = []
            for info in self.analyzer.imports.values():
                for vuln in info.security_vulnerabilities:
                    vuln_data.append({
                        'Package': info.name,
                        'CVE': vuln.cve_id,
                        'Severity': vuln.severity.value,
                        'CVSS Score': vuln.cvss_score,
                        'Description': vuln.description[:200] + '...' if len(vuln.description) > 200 else vuln.description,
                        'Exploit Available': vuln.exploit_available,
                        'Patch Available': vuln.patch_available
                    })
            
            if vuln_data:
                df_vuln = pd.DataFrame(vuln_data)
                df_vuln.to_excel(writer, sheet_name='Security Vulnerabilities', index=False)
            
            # ورقة التحليلات (تحتاج إلى دالة _prepare_analysis_data في analyzer)
            # analysis_data = self.analyzer._prepare_analysis_data()
            # for sheet_name, data in analysis_data.items():
            #     df = pd.DataFrame(data)
            #     df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    def _export_csv(self, output_path: str):
        """تصدير إلى CSV"""
        deps_data = []
        for info in self.analyzer.imports.values():
            deps_data.append({
                'Name': info.name,
                'Version': info.version,
                'Latest Version': info.latest_version,
                'Status': info.status.value,
                'Usage Count': info.usage_count,
                'Security Issues': len(info.security_vulnerabilities),
                'License': info.license_info.name if info.license_info else 'Unknown',
                'License Risk': info.license_info.risk_level if info.license_info else 'Unknown',
                'Deprecated': info.deprecated,
                'Performance Impact': info.performance_metrics.startup_impact or 0,
                'Size (KB)': (info.size or 0) / 1024 if info.size else 0
            })
        
        df_deps = pd.DataFrame(deps_data)
        df_deps.to_csv(output_path, index=False, encoding='utf-8')

    def _export_graphviz(self, output_path: str):
        """تصدير إلى Graphviz DOT"""
        self.analyzer.dependency_graph.visualize(output_path, format='dot')

    def _export_sqlite(self, output_path: str):
        """تصدير إلى قاعدة بيانات SQLite للاستعلامات المتقدمة"""
        conn = sqlite3.connect(output_path)
        
        # إنشاء الجداول
        conn.execute('''
            CREATE TABLE dependencies (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                version TEXT,
                latest_version TEXT,
                status TEXT,
                usage_count INTEGER,
                deprecated BOOLEAN,
                size INTEGER,
                license_name TEXT,
                license_risk TEXT
            )
        ''')
        
        # إدخال البيانات
        for info in self.analyzer.imports.values():
            conn.execute('''
                INSERT INTO dependencies (name, version, latest_version, status, usage_count, deprecated, size, license_name, license_risk)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                info.name,
                info.version,
                info.latest_version,
                info.status.value,
                info.usage_count,
                info.deprecated,
                info.size,
                info.license_info.name if info.license_info else None,
                info.license_info.risk_level if info.license_info else None
            ))
        
        conn.commit()
        conn.close()

    def _export_dashboard(self, output_path: str):
        """تصدير لوحة معلومات تفاعلية (مثال: HTML مع رسوم بيانية)"""
        # هذا سيعتمد على قوالب HTML معقدة وربما مكتبات JS للرسوم البيانية
        # يمكن استخدام generate_html_report هنا مع بيانات إضافية
        report_html = self._generate_html_report(self.report_generator.generate_comprehensive_report())
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_html)

    def _generate_markdown_report(self, report: Dict) -> str:
        """إنشاء تقرير Markdown"""
        md = f"# تقرير تحليل التبعيات المتقدم\n\n"
        md += f"**تم الإنشاء في:** {report['metadata']['generated_at']}\n"
        md += f"**إصدار المحلل:** {report['metadata']['analyzer_version']}\n"
        md += f"**وضع التحليل:** {report['metadata']['analysis_mode']}\n\n"
        
        md += "## إحصائيات التحليل\n"
        for key, value in report['metadata']['statistics'].items():
            md += f"- **{key.replace('_', ' ').title()}**: {value}\n"
        md += "\n"

        md += "## التبعيات\n"
        for dep in report['dependencies']:
            md += f"### {dep['name']} (الإصدار: {dep['version']})\n"
            md += f"- **الحالة**: {dep['status']}\n"
            if dep['latest_version']:
                md += f"- **أحدث إصدار متاح**: {dep['latest_version']}\n"
            if dep['license_info']:
                md += f"- **الترخيص**: {dep['license_info']['name']} (المخاطر: {dep['license_info']['risk_level']})\n"
            if dep['security_vulnerabilities']:
                md += f"- **الثغرات الأمنية**: {len(dep['security_vulnerabilities'])} (الأكثر خطورة: {dep['security_vulnerabilities'][0]['severity']})\n"
            md += "\n"
        
        return md

    def _generate_html_report(self, report: Dict) -> str:
        """إنشاء تقرير HTML تفاعلي"""
        # سيتم جلب القالب من html_templates.py
        from output.html_templates import get_html_template
        html_template = get_html_template()

        # بيانات الرسوم البيانية (مثال)
        critical_vulns = sum(1 for dep in report['dependencies'] for vuln in dep['security_vulnerabilities'] if vuln['severity'] == 'CRITICAL')
        high_vulns = sum(1 for dep in report['dependencies'] for vuln in dep['security_vulnerabilities'] if vuln['severity'] == 'HIGH')
        medium_vulns = sum(1 for dep in report['dependencies'] for vuln in dep['security_vulnerabilities'] if vuln['severity'] == 'MEDIUM')
        low_vulns = sum(1 for dep in report['dependencies'] for vuln in dep['security_vulnerabilities'] if vuln['severity'] == 'LOW')

        return html_template.format(
            generated_at=report['metadata']['generated_at'],
            total_files=report['metadata']['statistics']['total_files'],
            total_dependencies=report['metadata']['statistics']['total_dependencies'],
            critical_vulns=critical_vulns,
            high_vulns=high_vulns,
            medium_vulns=medium_vulns,
            low_vulns=low_vulns
        )

    def _generate_xml_report(self, report: Dict) -> str:
        """إنشاء تقرير XML"""
        root = ET.Element('DependencyAnalysisReport')

        metadata = ET.SubElement(root, 'Metadata')
        for key, value in report['metadata'].items():
            if isinstance(value, dict):
                sub_elem = ET.SubElement(metadata, key.capitalize())
                for sub_key, sub_value in value.items():
                    ET.SubElement(sub_elem, sub_key.replace('_', '').capitalize()).text = str(sub_value)
            else:
                ET.SubElement(metadata, key.capitalize()).text = str(value)

        dependencies_elem = ET.SubElement(root, 'Dependencies')
        for dep in report['dependencies']:
            dep_elem = ET.SubElement(dependencies_elem, 'Dependency')
            for key, value in dep.items():
                if isinstance(value, list):
                    list_elem = ET.SubElement(dep_elem, key.capitalize())
                    for item in value:
                        if isinstance(item, dict):
                            item_elem = ET.SubElement(list_elem, key.rstrip('s').capitalize())
                            for item_key, item_value in item.items():
                                ET.SubElement(item_elem, item_key.replace('_', '').capitalize()).text = str(item_value)
                        else:
                            ET.SubElement(list_elem, 'Item').text = str(item)
                elif isinstance(value, dict):
                    dict_elem = ET.SubElement(dep_elem, key.capitalize())
                    for dict_key, dict_value in value.items():
                        ET.SubElement(dict_elem, dict_key.replace('_', '').capitalize()).text = str(dict_value)
                else:
                    ET.SubElement(dep_elem, key.capitalize()).text = str(value)

        # Pretty print XML
        rough_string = ET.tostring(root, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

from datetime import datetime


