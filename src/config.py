"""
Configuration Layer (Pydantic Models)
=====================================
Type-safe configuration management with validation.
"""

import yaml
from pydantic import BaseModel, Field, validator
from typing import List, Tuple
from pathlib import Path


class TargetConfig(BaseModel):
    """Target URL and success detection configuration."""
    url: str = Field(..., description="Target Cisco Captive Portal URL")
    success_keywords: List[str] = Field(
        ..., description="Keywords indicating successful authentication")

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://captif2.univ-djelfa.dz:8005/index.php?zone=site_cisco",
                "success_keywords": ["logout", "welcome"]
            }
        }


class PerformanceConfig(BaseModel):
    """Performance and network tuning parameters."""
    max_concurrent: int = Field(
        10, ge=1, le=100, description="Max concurrent connections")
    timeout: int = Field(
        5, ge=1, le=60, description="Request timeout in seconds")
    max_retries: int = Field(3, ge=0, le=10, description="Max retry attempts")

    class Config:
        json_schema_extra = {
            "example": {
                "max_concurrent": 10,
                "timeout": 5,
                "max_retries": 3
            }
        }


class StealthConfig(BaseModel):
    """Anti-detection and stealth configurations."""
    enable_jitter: bool = Field(
        True, description="Enable random delays between requests")
    jitter_range: Tuple[float, float] = Field(
        (0.5, 1.5), description="Min/Max delay in seconds")
    rotate_user_agent: bool = Field(
        True, description="Rotate User-Agent headers")
    ssl_verification: bool = Field(
        False, description="Verify SSL certificates")

    @validator("jitter_range")
    def validate_jitter_range(cls, v):
        if v[0] < 0 or v[1] < v[0]:
            raise ValueError("Invalid jitter range")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "enable_jitter": True,
                "jitter_range": [0.5, 1.5],
                "rotate_user_agent": True,
                "ssl_verification": False
            }
        }


class FilesConfig(BaseModel):
    """File I/O configuration."""
    wordlist: str = Field("wordlist.txt", description="Path to wordlist file")
    output_dir: str = Field(
        "reports", description="Output directory for reports")

    class Config:
        json_schema_extra = {
            "example": {
                "wordlist": "wordlist.txt",
                "output_dir": "reports"
            }
        }


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field("INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    format: str = Field("json", pattern="^(json|plain)$")


class AppConfig(BaseModel):
    """Root application configuration."""
    target: TargetConfig
    performance: PerformanceConfig
    stealth: StealthConfig
    files: FilesConfig = Field(default_factory=FilesConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    @classmethod
    def load(cls, path: str = "config/settings.yaml") -> "AppConfig":
        """
        Load configuration from YAML file with validation.

        Args:
            path: Path to YAML configuration file

        Returns:
            Validated AppConfig instance

        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML is malformed
            ValueError: If validation fails
        """
        if not Path(path).exists():
            raise FileNotFoundError(f"Config file not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return cls(**data)

    def save(self, path: str = "config/settings.yaml"):
        """Save configuration to YAML file."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(self.dict(), f, default_flow_style=False)
