
def get_html_template():
    return """
        <!DOCTYPE html>
        <html lang="ar">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>تقرير تحليل التبعيات المتقدم</title>
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; }
                .card { background: white; margin: 10px 0; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                .vulnerability { border-left: 4px solid #dc3545; }
                .warning { border-left: 4px solid #ffc107; }
                .success { border-left: 4px solid #28a745; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>تقرير تحليل التبعيات المتقدم</h1>
                <p>تم إنشاؤه في: {generated_at}</p>
            </div>
            
            <div class="card">
                <h2>إحصائيات التحليل</h2>
                <p>عدد الملفات: {total_files} | عدد التبعيات: {total_dependencies}</p>
            </div>
            
            <div class="card">
                <h2>الثغرات الأمنية حسب الخطورة</h2>
                <canvas id="vulnerabilityChart" width="400" height="200"></canvas>
            </div>
            
            <script>
                // إضافة الرسوم البيانية التفاعلية
                const ctx = document.getElementById(\'vulnerabilityChart\').getContext(\'2d\');
                new Chart(ctx, {
                    type: \'bar\',
                    data: {
                        labels: [\'Critical\', \'High\', \'Medium\', \'Low\'],
                        datasets: [{
                            label: \'Security Vulnerabilities\',
                            data: [{critical_vulns}, {high_vulns}, {medium_vulns}, {low_vulns}],
                            backgroundColor: [\'#dc3545\', \'#fd7e14\', \'#ffc107\', \'#28a745\']
                        }]
                    }
                });
            </script>
        </body>
        </html>
        """


