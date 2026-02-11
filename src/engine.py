"""
Engine Layer (Async Task Orchestration)
========================================
Main audit engine orchestrating all components.
"""

import asyncio
from pathlib import Path
from loguru import logger
from typing import List

from .config import AppConfig
from .network import AsyncNetworkClient
from .analyzer import AnomalyDetector
from .reporter import ReportGenerator


class AuditEngine:
    """
    Main orchestration engine for captive portal auditing.
    Manages async workers, token extraction, and result aggregation.
    """

    def __init__(self, config: AppConfig):
        """
        Initialize audit engine.

        Args:
            config: AppConfig instance
        """
        self.config = config
        self.analyzer = AnomalyDetector(config)
        self.reporter = ReportGenerator(config.files.output_dir)
        self.results = []
        self.stats = {
            "total_probes": 0,
            "success": 0,
            "anomaly": 0,
            "fail": 0,
            "error": 0
        }

    async def _worker(
        self,
        worker_id: int,
        client: AsyncNetworkClient,
        queue: asyncio.Queue,
        tokens: dict
    ):
        """
        Worker coroutine for processing authentication attempts.

        Fixes a common asyncio bug where `queue.task_done()` may be
        called when no task was actually retrieved (causing ValueError).

        Behavior:
        1. Attempt to `queue.get()` outside the processing try/except so
           CancelledError can be handled separately.
        2. Only call `queue.task_done()` after successfully getting a code.
        """
        while True:
            # 1) Get a code from the queue. If the task is cancelled while
            # waiting here, handle CancelledError and exit cleanly without
            # calling task_done().
            try:
                code = await queue.get()
            except asyncio.CancelledError:
                logger.debug(f"Worker {worker_id} cancelled while waiting")
                return

            # 2) Process the code and always call task_done() exactly once
            # for each successful get().
            try:
                raw_result = await client.send_probe(code, tokens)

                analysis = self.analyzer.analyze(
                    raw_result, self.config.target.success_keywords)

                result = {**raw_result, **analysis}
                self.results.append(result)

                # Update statistics (guard unknown statuses)
                status = result.get("status", "UNKNOWN")
                key = status.lower() if status.lower() in self.stats else "error"
                self.stats[key] += 1
                self.stats["total_probes"] += 1

                # Logging
                if status == "SUCCESS":
                    logger.opt(colors=True).success(
                        f"<green>[✓]</green> <cyan>{code}</cyan> | {result.get('reason', '-')}"
                    )
                elif status == "ANOMALY":
                    logger.opt(colors=True).warning(
                        f"<yellow>[!]</yellow> <cyan>{code}</cyan> | {result.get('reason', '-')}"
                    )
                elif self.stats["total_probes"] % 10 == 0:
                    logger.info(
                        f"[~] Progress: {self.stats['total_probes']} probes sent")

            except Exception as e:
                logger.error(f"Worker {worker_id} error: {e}")

            finally:
                # Always mark the task as done for the code we successfully got
                try:
                    queue.task_done()
                except Exception:
                    # Defensive: should not normally happen, but avoid crashing
                    logger.debug(
                        f"Worker {worker_id} task_done() raised unexpectedly")

    async def _load_wordlist(self) -> List[str]:
        """
        Load and validate wordlist.

        Returns:
            List of valid codes (11 characters only)

        Raises:
            FileNotFoundError: If wordlist doesn't exist
        """
        wordlist_path = Path(self.config.files.wordlist)

        if not wordlist_path.exists():
            raise FileNotFoundError(
                f"Wordlist not found: {self.config.files.wordlist}")

        with open(wordlist_path, "r", encoding="utf-8") as f:
            codes = [
                line.strip()
                for line in f
                if line.strip() and len(line.strip()) == 11
            ]

        logger.info(f"📋 Loaded {len(codes)} valid codes from wordlist")
        return codes

    async def start(self):
        """
        Start the audit engine.
        Orchestrates token extraction, baseline calibration, and worker pool.
        """
        logger.info("🚀 Cisco Auditor Pro v6.0 - Enterprise Edition")
        logger.info(
            f"⚙️  Concurrent Workers: {self.config.performance.max_concurrent}")
        logger.info(f"⏱️  Timeout: {self.config.performance.timeout}s")

        # 1. Load wordlist
        try:
            codes = await self._load_wordlist()
        except FileNotFoundError as e:
            logger.error(f"Fatal: {e}")
            return

        # 2. Initialize network client
        async with AsyncNetworkClient(self.config) as client:

            # 3. Extract tokens
            logger.info("🔍 Extracting hidden tokens...")
            tokens = await client.extract_tokens()

            # 4. Baseline calibration
            logger.info("📊 Calibrating baseline (sending invalid probe)...")
            baseline_response = await client.send_probe("INVALID_BASELINE_TEST__", tokens)

            if not self.analyzer.set_baseline(baseline_response):
                logger.warning(
                    "⚠️  Baseline calibration failed, proceeding without anomaly detection")

            logger.info(
                f"✅ Baseline established | Status: {baseline_response['status']} | Len: {baseline_response['content_length']}")

            # 5. Setup queue and workers
            logger.info(
                f"👥 Spawning {self.config.performance.max_concurrent} workers...")
            queue = asyncio.Queue()

            # Populate queue
            for code in codes:
                queue.put_nowait(code)

            # Create worker tasks
            worker_tasks = [
                asyncio.create_task(
                    self._worker(i, client, queue, tokens)
                )
                for i in range(self.config.performance.max_concurrent)
            ]

            # 6. Wait for all probes to complete
            logger.info(f"🔄 Processing {len(codes)} codes...")
            await queue.join()

            # 7. Cleanup workers
            for task in worker_tasks:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        # 8. Generate reports
        logger.info("📈 Generating reports...")
        json_report, html_report = self.reporter.save_all(
            self.results, self.config)

        # 9. Print summary
        self._print_summary()

    def _print_summary(self):
        """Print final audit summary."""
        logger.info("=" * 60)
        logger.info("📊 AUDIT SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total Probes:        {self.stats['total_probes']}")
        logger.opt(colors=True).success(
            f"Successful Finds:    {self.stats['success']}")
        logger.opt(colors=True).warning(
            f"Anomalies:           {self.stats['anomaly']}")
        logger.info(f"Failed Attempts:     {self.stats['fail']}")
        logger.info(f"Errors:              {self.stats['error']}")
        logger.info("=" * 60)
