"""
Analysis Layer (Fingerprinting & Anomaly Detection)
====================================================
Intelligent response analysis with baseline comparison.
"""

from dataclasses import dataclass
from typing import Dict, List
from loguru import logger


@dataclass
class ResponseFingerprint:
    """Unique signature of a server response."""
    status: int
    content_length: int
    headers_hash: int
    response_time: float

    def __repr__(self):
        return f"FP(status={self.status}, len={self.content_length}, hash={self.headers_hash})"


class AnomalyDetector:
    """
    Detects successful authentication through anomaly detection.

    Strategy:
    1. Establish baseline (send invalid code)
    2. Compare each response against baseline
    3. Detect deviations (length, status code, etc.)
    4. Cross-validate with keyword detection
    """

    def __init__(self, config):
        """
        Initialize detector.

        Args:
            config: AppConfig instance
        """
        self.config = config
        self.baseline: ResponseFingerprint = None
        self.baseline_set = False

    def set_baseline(self, data: Dict):
        """
        Establish baseline response fingerprint.

        Args:
            data: Raw response data from invalid probe
        """
        if "error" in data:
            logger.warning(f"⚠️  Baseline request failed: {data['error']}")
            return False

        self.baseline = ResponseFingerprint(
            status=data['status'],
            content_length=data['content_length'],
            headers_hash=data['headers_hash'],
            response_time=data['response_time']
        )

        self.baseline_set = True
        logger.info(f"✅ Baseline established: {self.baseline}")
        return True

    def analyze(self, result: Dict, success_keywords: List[str]) -> Dict:
        """
        Analyze response and determine if authentication succeeded.

        Args:
            result: Response data from send_probe()
            success_keywords: Keywords indicating success

        Returns:
            Analysis result {status, reason, confidence}
        """

        # 1. Check for network errors
        if "error" in result and result["error"]:
            return {
                "status": "ERROR",
                "reason": f"Network error: {result['error']}",
                "confidence": 0.0,
                "anomaly_score": 0.0
            }

        # 2. Keyword-based detection (Exact match)
        text_preview = result['text_preview']
        for kw in success_keywords:
            if kw.lower() in text_preview:
                logger.success(f"✅ Keyword matched: '{kw}'")
                return {
                    "status": "SUCCESS",
                    "reason": f"Keyword detected: '{kw}'",
                    "confidence": 0.95,
                    "anomaly_score": 1.0
                }

        # 3. Anomaly detection (if baseline exists)
        if self.baseline_set:
            anomalies = self._detect_anomalies(result)

            if anomalies["score"] > 0.7:
                return {
                    "status": "ANOMALY",
                    "reason": f"Deviation detected: {anomalies['reasons']}",
                    "confidence": anomalies["score"],
                    "anomaly_score": anomalies["score"]
                }

        # 4. Default: Failed attempt
        return {
            "status": "FAIL",
            "reason": "Matches baseline fingerprint",
            "confidence": 0.0,
            "anomaly_score": 0.0
        }

    def _detect_anomalies(self, result: Dict) -> Dict:
        """
        Compare response against baseline to detect anomalies.

        Args:
            result: Response data

        Returns:
            Anomaly analysis {score, reasons}
        """
        reasons = []
        score = 0.0

        # 1. Status code deviation
        if result['status'] != self.baseline.status:
            reasons.append(
                f"Status {result['status']} vs baseline {self.baseline.status}")
            score += 0.3

        # 2. Content length deviation (> 10%)
        len_diff = abs(result['content_length'] - self.baseline.content_length)
        len_threshold = self.baseline.content_length * 0.15

        if len_diff > len_threshold:
            percent_diff = (len_diff / self.baseline.content_length) * 100
            reasons.append(f"Content length +{percent_diff:.1f}%")
            score += 0.4

        # 3. Response time deviation (2x slower/faster)
        if result['response_time'] > 0:
            time_ratio = result['response_time'] / \
                (self.baseline.response_time + 0.1)
            if time_ratio > 2.0 or time_ratio < 0.5:
                reasons.append(f"Response time {time_ratio:.1f}x")
                score += 0.2

        # 4. Headers changed
        if result['headers_hash'] != self.baseline.headers_hash:
            reasons.append("Response headers changed")
            score += 0.2

        return {
            "score": min(score, 1.0),
            "reasons": " | ".join(reasons) if reasons else "Minor deviations"
        }
