"""
Cisco Auditor Pro - Enterprise Edition
======================================
Asynchronous Captive Portal Security Auditor
"""

__version__ = "6.0.0"
__author__ = "Soufiane"
__license__ = "MIT"

from .config import AppConfig
from .engine import AuditEngine

__all__ = ["AppConfig", "AuditEngine"]
