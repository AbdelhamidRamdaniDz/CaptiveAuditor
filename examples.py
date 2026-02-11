#!/usr/bin/env python3
"""
Advanced Usage Examples - Cisco Auditor Pro v6.0
================================================
Demonstrates programmatic usage and advanced configurations.
"""

import asyncio
import json
from pathlib import Path
from src.config import AppConfig
from src.engine import AuditEngine
from src.network import AsyncNetworkClient
from src.analyzer import AnomalyDetector


# Example 1: Basic Audit Run
async def example_basic_audit():
    """Run a basic audit with default configuration."""
    print("\n" + "="*60)
    print("Example 1: Basic Audit")
    print("="*60)

    config = AppConfig.load("config/settings.yaml")
    engine = AuditEngine(config)
    await engine.start()


# Example 2: Custom Configuration Programmatically
async def example_custom_config():
    """Create and use custom configuration without YAML."""
    print("\n" + "="*60)
    print("Example 2: Programmatic Configuration")
    print("="*60)

    from src.config import (
        AppConfig, TargetConfig, PerformanceConfig,
        StealthConfig, FilesConfig, LoggingConfig
    )

    config = AppConfig(
        target=TargetConfig(
            url="https://captif2.univ-djelfa.dz:8005/index.php?zone=site_cisco",
            success_keywords=["logout", "welcome", "redirect"]
        ),
        performance=PerformanceConfig(
            max_concurrent=5,      # Fewer workers for stability
            timeout=7,
            max_retries=2
        ),
        stealth=StealthConfig(
            enable_jitter=True,
            jitter_range=(0.3, 1.0),
            rotate_user_agent=True,
            ssl_verification=False
        ),
        files=FilesConfig(
            wordlist="wordlist.txt",
            output_dir="reports"
        ),
        logging=LoggingConfig(
            level="DEBUG",
            format="json"
        )
    )

    print(f"✅ Created config: {config}")
    engine = AuditEngine(config)
    await engine.start()


# Example 3: Manual Network Testing
async def example_network_testing():
    """Test network connectivity and token extraction manually."""
    print("\n" + "="*60)
    print("Example 3: Manual Network Testing")
    print("="*60)

    config = AppConfig.load("config/settings.yaml")

    async with AsyncNetworkClient(config) as client:
        # Extract tokens
        print("🔍 Extracting tokens...")
        tokens = await client.extract_tokens()
        print(f"✅ Tokens: {tokens}")

        # Test valid code
        print("\n📤 Testing code: EcU8zAPDaw6")
        result = await client.send_probe("EcU8zAPDaw6", tokens)
        print(f"Response: {json.dumps(result, indent=2)}")

        # Test invalid code
        print("\n📤 Testing code: INVALID____")
        result = await client.send_probe("INVALID____", tokens)
        print(f"Response: {json.dumps(result, indent=2)}")


# Example 4: Anomaly Detection Analysis
async def example_anomaly_detection():
    """Demonstrate anomaly detection capabilities."""
    print("\n" + "="*60)
    print("Example 4: Anomaly Detection Analysis")
    print("="*60)

    config = AppConfig.load("config/settings.yaml")
    detector = AnomalyDetector(config)

    # Simulate baseline response
    baseline_data = {
        "status": 200,
        "content_length": 5000,
        "headers_hash": 12345,
        "response_time": 1.2,
        "error": None,
        "text_preview": "invalid password"
    }

    print(f"Setting baseline: {baseline_data}")
    detector.set_baseline(baseline_data)

    # Simulate test responses
    test_cases = [
        {
            "name": "Normal (fail)",
            "data": {
                "status": 200,
                "content_length": 5050,
                "headers_hash": 12345,
                "response_time": 1.1,
                "error": None,
                "text_preview": "invalid password",
                "code": "TEST1_TEST_"
            },
            "keywords": ["logout"]
        },
        {
            "name": "Success (keyword found)",
            "data": {
                "status": 200,
                "content_length": 8000,
                "headers_hash": 99999,
                "response_time": 0.8,
                "error": None,
                "text_preview": "welcome back user! logout button here",
                "code": "TEST2_TEST_"
            },
            "keywords": ["logout", "welcome"]
        },
        {
            "name": "Anomaly (size change)",
            "data": {
                "status": 200,
                "content_length": 6200,  # 24% increase
                "headers_hash": 12345,
                "response_time": 1.5,
                "error": None,
                "text_preview": "invalid password",
                "code": "TEST3_TEST_"
            },
            "keywords": ["logout"]
        }
    ]

    for test in test_cases:
        print(f"\n Testing: {test['name']}")
        result = detector.analyze(test['data'], test['keywords'])
        print(f"   Status: {result['status']}")
        print(f"   Reason: {result['reason']}")
        print(f"   Confidence: {result['confidence']:.2%}")


# Example 5: Batch Processing Multiple Wordlists
async def example_batch_processing():
    """Process multiple wordlists sequentially."""
    print("\n" + "="*60)
    print("Example 5: Batch Processing")
    print("="*60)

    wordlists = [
        ("wordlist1.txt", "reports/audit_batch_1"),
        ("wordlist2.txt", "reports/audit_batch_2"),
        ("wordlist3.txt", "reports/audit_batch_3")
    ]

    for wordlist, output_dir in wordlists:
        if not Path(wordlist).exists():
            print(f"⏭️  Skipping (not found): {wordlist}")
            continue

        print(f"\n📋 Processing: {wordlist}")
        config = AppConfig.load("config/settings.yaml")
        config.files.wordlist = wordlist
        config.files.output_dir = output_dir

        engine = AuditEngine(config)
        await engine.start()


# Example 6: Analyzing Results Programmatically
def example_result_analysis():
    """Parse and analyze saved reports."""
    print("\n" + "="*60)
    print("Example 6: Result Analysis")
    print("="*60)

    # Find latest report
    report_dir = Path("reports")
    json_reports = sorted(report_dir.glob("audit_*.json"))

    if not json_reports:
        print("No reports found. Run an audit first.")
        return

    latest_report = json_reports[-1]
    print(f"📊 Analyzing: {latest_report.name}")

    with open(latest_report, "r") as f:
        data = json.load(f)

    # Extract statistics
    meta = data["meta"]
    results = data["results"]

    print(f"\n✅ Successful Finds: {meta['successful_finds']}")
    print(f"⚠️  Anomalies: {meta['anomalies']}")
    print(
        f"❌ Failed: {meta['total_probes'] - meta['successful_finds'] - meta['anomalies']}")

    # List successful codes
    successes = [r for r in results if r.get("status") == "SUCCESS"]
    if successes:
        print(f"\n🔓 Valid Codes Found:")
        for result in successes:
            print(f"   • {result['code']} ({result['reason']})")


async def main():
    """Run all examples."""
    print("""
╔════════════════════════════════════════════════════════════╗
║         Cisco Auditor Pro v6.0 - Advanced Examples        ║
╚════════════════════════════════════════════════════════════╝
    """)

    # Uncomment to run examples

    # 1. Basic audit with default config
    # await example_basic_audit()

    # 2. Custom programmatic config
    # await example_custom_config()

    # 3. Manual network testing
    # await example_network_testing()

    # 4. Anomaly detection demo
    # await example_anomaly_detection()

    # 5. Batch processing
    # await example_batch_processing()

    # 6. Result analysis (synchronous)
    example_result_analysis()


if __name__ == "__main__":
    import sys

    # Windows fix
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(main())
