
import time
import psutil
import tracemalloc
import inspect
import logging
from pathlib import Path

from core.models import PerformanceMetrics

logger = logging.getLogger("AdvancedDependencyAnalyzer")

class PerformanceProfiler:
    def __init__(self):
        self.metrics = {}
        tracemalloc.start()
    
    def profile_import(self, module_name: str) -> PerformanceMetrics:
        if module_name in self.metrics:
            return self.metrics[module_name]
        
        metrics = PerformanceMetrics()
        
        try:
            # قياس وقت الاستيراد
            start_time = time.perf_counter()
            module = __import__(module_name)
            metrics.import_time = time.perf_counter() - start_time
            
            # قياس استخدام الذاكرة
            mem_usage = psutil.Process().memory_info().rss / (1024 * 1024) # in MB
            metrics.memory_usage = mem_usage
            
            # قياس استخدام CPU
            process = psutil.Process()
            cpu_start = process.cpu_percent()
            time.sleep(0.1)
            cpu_end = process.cpu_percent()
            metrics.cpu_usage = cpu_end - cpu_start
            
            # قياس حجم الملفات
            try:
                module_path = inspect.getfile(module)
                metrics.size_on_disk = sum(f.stat().st_size for f in Path(module_path).parent.rglob("*") 
                                         if f.is_file())
            except:
                pass
            
            # تأثير بدء التشغيل
            metrics.startup_impact = metrics.import_time + (metrics.memory_usage or 0)
            
        except Exception as e:
            logger.warning(f"Failed to profile {module_name}: {e}")
        
        self.metrics[module_name] = metrics
        return metrics



