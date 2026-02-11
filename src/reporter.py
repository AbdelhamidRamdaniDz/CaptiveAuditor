"""
Reporting Layer (JSON & HTML Reports)
======================================
Generate professional audit reports.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from loguru import logger


class ReportGenerator:
    """Generate and save audit reports in JSON and HTML formats."""

    def __init__(self, output_dir: str):
        """
        Initialize report generator.

        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_json(self, results: list, metadata: dict = None) -> str:
        """
        Save results as JSON report.

        Args:
            results: List of audit results
            metadata: Additional metadata to include

        Returns:
            Path to saved report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"audit_{timestamp}.json"

        report = {
            "meta": {
                "timestamp": datetime.now().isoformat(),
                "total_probes": len(results),
                "successful_finds": len([r for r in results if r.get("status") == "SUCCESS"]),
                "anomalies": len([r for r in results if r.get("status") == "ANOMALY"]),
                **(metadata or {})
            },
            "results": results
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        logger.info(f"📄 JSON report saved: {filename}")
        return str(filename)

    def save_html(self, results: list, config=None) -> str:
        """
        Save results as HTML report.

        Args:
            results: List of audit results
            config: AppConfig for metadata

        Returns:
            Path to saved report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.output_dir / f"audit_{timestamp}.html"

        # Calculate statistics
        total = len(results)
        successes = [r for r in results if r.get("status") == "SUCCESS"]
        anomalies = [r for r in results if r.get("status") == "ANOMALY"]
        failures = [r for r in results if r.get("status") == "FAIL"]

        # HTML template
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cisco Auditor Pro - Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        .header h1 {{ color: #333; margin-bottom: 10px; }}
        .header p {{ color: #666; font-size: 14px; }}
        .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-top: 20px; }}
        .stat-box {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }}
        .stat-box.success {{ background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%); }}
        .stat-box.anomaly {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }}
        .stat-box.fail {{ background: linear-gradient(135deg, #4c63d2 0%, #bc34a6 100%); }}
        .stat-box h3 {{ font-size: 28px; }}
        .stat-box p {{ font-size: 12px; opacity: 0.9; margin-top: 5px; }}
        .results {{ background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .results-header {{ background: #f8f9fa; padding: 20px; border-bottom: 1px solid #e0e0e0; }}
        .results-header h2 {{ color: #333; font-size: 18px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th {{ background: #f8f9fa; padding: 12px; text-align: left; font-weight: 600; color: #333; border-bottom: 1px solid #e0e0e0; font-size: 13px; }}
        td {{ padding: 12px; border-bottom: 1px solid #f0f0f0; font-size: 13px; }}
        tr:hover {{ background: #f5f5f5; }}
        .status-badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; }}
        .badge-success {{ background: #d4edda; color: #155724; }}
        .badge-anomaly {{ background: #f8d7da; color: #721c24; }}
        .badge-fail {{ background: #e2e3e5; color: #383d41; }}
        .footer {{ text-align: center; color: white; margin-top: 20px; font-size: 13px; }}
        @media (max-width: 768px) {{
            .stats {{ grid-template-columns: repeat(2, 1fr); }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔐 Cisco Auditor Pro - Security Report</h1>
            <p><strong>Generated:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            {f"<p><strong>Target:</strong> {config.target.url}</p>" if config else ""}
        </div>

        <div class="stats">
            <div class="stat-box">
                <h3>{total}</h3>
                <p>Total Probes</p>
            </div>
            <div class="stat-box success">
                <h3>{len(successes)}</h3>
                <p>Successful Finds</p>
            </div>
            <div class="stat-box anomaly">
                <h3>{len(anomalies)}</h3>
                <p>Anomalies Detected</p>
            </div>
            <div class="stat-box fail">
                <h3>{len(failures)}</h3>
                <p>Failed Attempts</p>
            </div>
        </div>

        <div class="results" style="margin-top: 20px;">
            <div class="results-header">
                <h2>📊 Detailed Results</h2>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>Code</th>
                        <th>Status</th>
                        <th>HTTP Status</th>
                        <th>Content Length</th>
                        <th>Response Time</th>
                        <th>Reason</th>
                    </tr>
                </thead>
                <tbody>
"""

        for r in results:
            status = r.get("status", "UNKNOWN")
            badge_class = f"badge-{status.lower()}" if status.lower() in [
                "success", "anomaly", "fail"] else "badge-fail"

            html_content += f"""
                    <tr>
                        <td><code>{r.get('code', 'N/A')}</code></td>
                        <td><span class="status-badge {badge_class}">{status}</span></td>
                        <td>{r.get('status', r.get('status', 'N/A'))}</td>
                        <td>{r.get('content_length', 0)} B</td>
                        <td>{r.get('response_time', 0):.3f}s</td>
                        <td>{r.get('reason', '-')}</td>
                    </tr>
"""

        html_content += """
                </tbody>
            </table>
        </div>

        <div class="footer">
            <p>Cisco Auditor Pro v6.0 | Enterprise Security Assessment Tool</p>
        </div>
    </div>
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        logger.info(f"📊 HTML report saved: {filename}")
        return str(filename)

    def save_all(self, results: list, config=None) -> tuple:
        """
        Save both JSON and HTML reports.

        Returns:
            Tuple of (json_path, html_path)
        """
        json_path = self.save_json(results, metadata={"config": str(config)})
        html_path = self.save_html(results, config)
        return (json_path, html_path)
