
import argparse
import asyncio
import logging
import sys

from rich.panel import Panel
import orjson

from core.analyzer import AdvancedPythonDependencyAnalyzer
from core.models import AnalysisMode, OutputFormat
from core.logging_setup import setup_logging
from output.format_exporters import FormatExporters
from output.report_generator import ReportGenerator

async def main():
    logger, console = setup_logging()

    parser = argparse.ArgumentParser(description="أداة متقدمة لتحليل تبعيات بايثون - الإصدار المحسن")
    parser.add_argument("path", help="مسار المشروع للتحليل")
    parser.add_argument("--mode", choices=[m.value for m in AnalysisMode], 
                       default="standard", help="وضع التحليل المتقدم")
    parser.add_argument("--output-dir", help="مجلد المخرجات للتقارير")
    parser.add_argument("--formats", nargs="+", 
                       choices=[f.value for f in OutputFormat],
                       default=["json", "html", "dashboard"], help="تنسيقات المخرجات المتعددة")
    parser.add_argument("--max-workers", type=int, help="أقصى عدد للعمال المتوازيين")
    parser.add_argument("--clear-cache", action="store_true", help="مسح الذاكرة المؤقتة بالكامل")
    parser.add_argument("--config", help="مسار ملف الإعدادات المخصص")
    parser.add_argument("--no-cache", action="store_true", help="تعطيل الذاكرة المؤقتة")
    parser.add_argument("--verbose", "-v", action="count", default=0, help="زيادة مستوى التفاصيل")
    parser.add_argument("--quiet", "-q", action="store_true", help="التشغيل بصمت")
    
    args = parser.parse_args()
    
    # ضبط مستوى التسجيل
    if args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif args.verbose >= 2:
        logging.getLogger().setLevel(logging.DEBUG)
    elif args.verbose >= 1:
        logging.getLogger().setLevel(logging.INFO)
    
    analyzer = AdvancedPythonDependencyAnalyzer(
        mode=AnalysisMode(args.mode),
        max_workers=args.max_workers,
        config_path=args.config,
        console=console # Pass the console instance
    )
    
    if args.no_cache:
        analyzer.cache_manager.disable_disk_cache()
    
    if args.clear_cache:
        analyzer.cache_manager.clear()
        console.print("[bold green]✓ تم مسح الذاكرة المؤقتة[/bold green]")
    
    console.print(Panel.fit(
        "[bold cyan]بدء التحليل المتقدم للتبعيات...[/bold cyan]",
        title="Advanced Dependency Analyzer"
    ))
    
    try:
        stats = await analyzer.analyze_project_async(args.path)
        
        report_generator = ReportGenerator(analyzer)
        format_exporters = FormatExporters(analyzer, report_generator)

        if args.output_dir:
            format_exporters.export_multiple_formats(args.output_dir, 
                                           [OutputFormat(f) for f in args.formats])
            console.print(f"[bold green]✓ تم تصدير التقارير إلى {args.output_dir}[/bold green]")
        else:
            report = report_generator.generate_comprehensive_report()
            
            # عرض تقرير ملون في الكونسول
            console.print(Panel.fit(
                orjson.dumps(report, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS).decode(),
                title="[bold green]تقرير تحليل التبعيات المتقدم[/bold green]",
                subtitle=f"تم تحليل {stats['total_files']} ملف في {stats['processing_time']:.2f} ثانية"
            ))
    
    except KeyboardInterrupt:
        console.print("[bold yellow]تم إيقاف التحليل بواسطة المستخدم[/bold yellow]")
    except Exception as e:
        logger.error(f"خطأ في التحليل: {e}", exc_info=True)
        # sentry_sdk.capture_exception(e) # This would be in the logging_setup
        sys.exit(1)

if __name__ == "__main__":
    # uvloop.install() # This is in logging_setup
    asyncio.run(main())


