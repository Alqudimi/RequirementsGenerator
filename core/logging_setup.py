
import logging
import os
import sentry_sdk
import asyncio
import uvloop
from rich.logging import RichHandler
from rich.console import Console

# تهيئة حلقة الأحداث لتحسين الأداء
asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

# إعداد متقدم للـ logging مع Rich
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, markup=True)]
    )
    logger = logging.getLogger("AdvancedDependencyAnalyzer")

    # تهيئة Sentry للرصد (اختياري)
    try:
        sentry_sdk.init(
            dsn=os.getenv('SENTRY_DSN', ''),
            traces_sample_rate=1.0,
            profiles_sample_rate=1.0,
            environment=os.getenv('ENVIRONMENT', 'production'),
            release=f"advanced-dependency-analyzer@{os.getenv('VERSION', '2.0.0')}"
        )
    except Exception as e:
        logger.debug(f"Sentry initialization failed: {e}")

    return logger, Console()



