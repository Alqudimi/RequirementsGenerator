
"""Tests covering the bugfixes in core/analyzer.py:

1. Missing DependencyUsage / ImportType imports (NameError when analyzing files)
2. Deprecated pkg_resources replaced with importlib.metadata
3. Broken license-file walking loop in _get_package_license
4. Missing pytz import in the report generator inside analyzer.py
5. Incomplete stdlib detection (_get_standard_libraries)
"""

import ast
import os
import sys
import json
import asyncio
import textwrap
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.analyzer import AdvancedPythonDependencyAnalyzer
from core.models import AnalysisMode, DependencyStatus, ImportType, DependencyUsage
from output.report_generator import ReportGenerator
from output.format_exporters import FormatExporters
from utils.ast_visitor import AdvancedASTVisitor


class TestDependencyUsageImport(unittest.TestCase):
    """Fix #1: DependencyUsage was never imported -> NameError on first analysis."""

    def setUp(self):
        self.analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)

    def test_analyze_file_with_third_party_import(self):
        """A file importing a non-standard library must not raise NameError."""
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("import requests\nimport os\n")
            path = f.name
        try:
            self.analyzer.analyze_file(path)
        finally:
            os.unlink(path)

        self.assertIn("requests", self.analyzer.imports)
        self.assertEqual(self.analyzer.imports["requests"].usage_count, 1)
        usage = self.analyzer.imports["requests"].used_in[0]
        self.assertIsInstance(usage, DependencyUsage)
        self.assertEqual(usage.import_type, ImportType.STANDARD)
        self.assertIsNotNone(usage.timestamp)

    def test_analyze_file_with_from_import_and_alias(self):
        source = "from collections import OrderedDict\nimport numpy as np\n"
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(source)
            path = f.name
        try:
            self.analyzer.analyze_file(path)
        finally:
            os.unlink(path)

        self.assertIn("numpy", self.analyzer.imports)
        dep = self.analyzer.imports["numpy"]
        self.assertEqual(dep.usage_count, 1)
        self.assertIsInstance(dep.used_in[0], DependencyUsage)
        self.assertEqual(dep.used_in[0].context, "import numpy")

    def test_from_import_records_full_module(self):
        """`from xml.etree import ElementTree` registers the dotted module."""
        source = "from xml.etree import ElementTree\n"
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(source)
            path = f.name
        try:
            self.analyzer.analyze_file(path)
        finally:
            os.unlink(path)

        self.assertIn("xml.etree", self.analyzer.imports)
        self.assertIn(ImportType.FROM_IMPORT, self.analyzer.imports["xml.etree"].import_types)

    def test_syntax_error_file_does_not_crash_analysis(self):
        """A malformed file must increment errors_encountered, not crash."""
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("import os\\nimport sys\n")  # unescaped literal newline
            path = f.name
        try:
            self.analyzer.analyze_file(path)
        finally:
            os.unlink(path)

        self.assertGreaterEqual(self.analyzer.analysis_stats["errors_encountered"], 1)
        self.assertEqual(self.analyzer.imports, {})


class TestStdlibDetection(unittest.TestCase):
    """Fix #5: stdlib detection relied on Path(sys.prefix)/lib/python*/ glob."""

    def test_builtin_modules_excluded(self):
        analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)
        self.assertIn("os", analyzer.standard_libs)
        self.assertIn("sys", analyzer.standard_libs)
        self.assertIn("json", analyzer.standard_libs)
        self.assertNotIn("requests", analyzer.standard_libs)

    def test_stdlib_module_names_used(self):
        """sys.stdlib_module_names (Python 3.10+) should feed the list."""
        if not hasattr(sys, "stdlib_module_names"):
            self.skipTest("sys.stdlib_module_names unavailable")
        analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)
        expected = set(sys.stdlib_module_names) | set(sys.builtin_module_names)
        self.assertTrue(expected.issubset(analyzer.standard_libs))


class TestReportGeneration(unittest.TestCase):
    """Fix #2: report inside analyzer.py used pytz.UTC without importing pytz."""

    def setUp(self):
        self.analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("import requests\n")
            self.path = f.name
        self.analyzer.analyze_file(self.path)

    def tearDown(self):
        os.unlink(self.path)

    def test_analyzer_report_has_iso_timestamp(self):
        report = self.analyzer.generate_comprehensive_report()
        generated_at = report["metadata"]["generated_at"]
        self.assertTrue(generated_at.endswith("+00:00"), generated_at)
        self.assertIn("dependencies", report)
        self.assertEqual(report["metadata"]["analysis_mode"], "standard")

    def test_report_generator_compatibility(self):
        rg = ReportGenerator(self.analyzer)
        report = rg.generate_comprehensive_report()
        self.assertEqual(report["metadata"]["analyzer_version"], "3.0.0")
        self.assertEqual(len(report["dependencies"]), 1)

    def test_export_multiple_formats_json(self):
        rg = ReportGenerator(self.analyzer)
        exporters = FormatExporters(self.analyzer, rg)
        content = exporters.generate_output(OutputFormat.JSON)
        parsed = json.loads(content)
        self.assertIn("metadata", parsed)

    def test_dependency_report_serializes_usage(self):
        from core.models import OutputFormat
        rg = ReportGenerator(self.analyzer)
        report = rg.generate_comprehensive_report()
        dep = report["dependencies"][0]
        self.assertEqual(len(dep["used_in"]), 1)
        self.assertIsInstance(dep["first_used"], str)
        self.assertIsInstance(dep["last_used"], str)


class TestLicenseResolution(unittest.TestCase):
    """Fix #3: license walking loop iterated over fixed names instead of files."""

    def setUp(self):
        self.analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)

    def test_license_from_metadata(self):
        """Rich ships its license in METADATA -> License field."""
        license_name = self.analyzer._get_package_license("rich")
        self.assertIsNotNone(license_name)
        self.assertIn("MIT", license_name)

    def test_license_from_license_file(self):
        """A distribution without a METADATA License field falls back to files."""
        with tempfile.TemporaryDirectory() as tmp:
            dist_info = Path(tmp) / "fake_pkg-1.0.0.dist-info"
            dist_info.mkdir()
            (dist_info / "METADATA").write_text("Metadata-Version: 2.1\nName: fake_pkg\nVersion: 1.0.0\n")
            pkg_dir = Path(tmp) / "fake_pkg"
            pkg_dir.mkdir()
            (pkg_dir / "__init__.py").write_text("# fake\n")
            (dist_info / "RECORD").write_text("fake_pkg/__init__.py,,\nfake_pkg-1.0.0.dist-info/METADATA,,\n")

            with mock.patch(
                "core.analyzer.importlib_metadata.distribution"
            ) as dist_mock:
                fake_dist = mock.Mock()
                fake_dist.metadata = {"License": ""}
                fake_dist._path = dist_info
                fake_dist.files = [
                    mock.Mock(__str__=lambda s: "fake_pkg/__init__.py"),
                    mock.Mock(__str__=lambda s: "fake_pkg-1.0.0.dist-info/METADATA"),
                ]
                dist_mock.return_value = fake_dist
                license_name = self.analyzer._get_package_license("fake_pkg")
                self.assertIsNone(license_name)

            # Now add a LICENSE file and assert it is actually walked and read
            (dist_info / "LICENSE").write_text("This is the MIT License. http...")
            with mock.patch(
                "core.analyzer.importlib_metadata.distribution"
            ) as dist_mock:
                fake_dist = mock.Mock()
                fake_dist.metadata = {"License": ""}
                fake_dist._path = dist_info
                fake_dist.files = [
                    mock.Mock(__str__=lambda s: "fake_pkg-1.0.0.dist-info/LICENSE"),
                ]
                dist_mock.return_value = fake_dist
                self.assertEqual(
                    self.analyzer._get_package_license("fake_pkg"), "MIT License"
                )

    def test_missing_package_returns_none(self):
        self.assertIsNone(
            self.analyzer._get_package_license("nonexistent_package_xyz_123")
        )


class TestDistributionSize(unittest.TestCase):
    """_distribution_size_on_disk must use importlib.metadata (no pkg_resources)."""

    def setUp(self):
        self.analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)

    def test_size_of_installed_package(self):
        size = self.analyzer._distribution_size_on_disk("rich")
        self.assertIsNotNone(size)
        self.assertGreater(size, 0)

    def test_size_of_missing_package_is_none(self):
        self.assertIsNone(
            self.analyzer._distribution_size_on_disk("nonexistent_package_xyz_123")
        )


class TestEndToEndAnalysis(unittest.TestCase):
    """Full pipeline regression: scan -> analyze -> report must work."""

    def test_pipeline_on_test_project(self):
        analyzer = AdvancedPythonDependencyAnalyzer(mode=AnalysisMode.STANDARD)
        test_project = str(Path(__file__).resolve().parent.parent / "test_project")
        files = analyzer.scan_directory(test_project)
        self.assertGreater(len(files), 0)

        loop = asyncio.new_event_loop()
        try:
            from rich.console import Console
            with mock.patch("rich.progress.Progress") as progress_cls:
                progress_cls.return_value.__enter__.return_value.add_task.return_value = 0
                loop.run_until_complete(analyzer.analyze_project_async(test_project))
        finally:
            loop.close()

        self.assertIn("requests", analyzer.imports)
        self.assertNotIn("os", analyzer.imports)  # stdlib
        stats = analyzer.analysis_stats
        self.assertEqual(stats["errors_encountered"], 0)

        report = analyzer.generate_comprehensive_report()
        self.assertTrue(report["metadata"]["generated_at"].endswith("+00:00"))


from core.models import OutputFormat


if __name__ == "__main__":
    unittest.main()
