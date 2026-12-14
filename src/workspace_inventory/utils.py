"""Workspace links and timestamp formatting without a PySpark dependency."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from pyspark.sql import SparkSession


def workspace_url(spark: "SparkSession") -> str:
    """Read the workspace URL from the supplied Databricks Spark session."""
    return normalize_host(spark.conf.get("spark.databricks.workspaceUrl"))


def normalize_host(host: str) -> str:
    """Return an HTTPS workspace base URL without a trailing slash."""
    return "https://" + host.strip().removeprefix("https://").removeprefix("http://").rstrip("/")


def table_link(host: str, catalog: str, schema: str, table: str) -> str:
    """Build a direct Catalog Explorer link."""
    return f"{normalize_host(host)}/explore/data/{catalog}/{schema}/{table}"


def job_link(host: str, job_id: int) -> str:
    """Build a direct workflow link."""
    return f"{normalize_host(host)}/jobs/{job_id}"


def format_created_time(milliseconds: Optional[int]) -> Optional[str]:
    """Format epoch milliseconds as YYYY-MM-DD HH:MM in UTC."""
    if milliseconds is None:
        return None
    return datetime.fromtimestamp(milliseconds / 1000, tz=timezone.utc).strftime(
        "%Y-%m-%d %H:%M"
    )
