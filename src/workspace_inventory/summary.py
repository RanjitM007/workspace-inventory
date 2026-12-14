"""Counts for inventory DataFrames."""

from typing import TYPE_CHECKING, Any, Dict, Optional

if TYPE_CHECKING:
    from pyspark.sql import DataFrame


def summary(
    tables: Optional["DataFrame"] = None,
    workflows: Optional["DataFrame"] = None,
) -> Dict[str, Any]:
    """Count supplied inventories and group workflow counts by type and status.

    Omitted inventories are excluded from the result. Spark actions execute
    immediately; workflow totals are derived from the grouped counts.
    """
    result: Dict[str, Any] = {}
    if tables is not None:
        result["tables"] = {"total": tables.count()}
    if workflows is not None:
        by_run_type: Dict[str, int] = {}
        by_status: Dict[str, int] = {}
        total = 0
        for row in workflows.groupBy("run_type", "status").count().collect():
            count = row["count"]
            total += count
            run_type, status = row["run_type"], row["status"]
            by_run_type[run_type] = by_run_type.get(run_type, 0) + count
            by_status[status] = by_status.get(status, 0) + count
        result["workflows"] = {
            "total": total, "by_run_type": by_run_type, "by_status": by_status,
        }
    return result
