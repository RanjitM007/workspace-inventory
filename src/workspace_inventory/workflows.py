"""Databricks job inventory and pure-Python metadata extraction."""

from typing import TYPE_CHECKING, Any, Optional

from .filters import matches_user
from .utils import format_created_time, job_link, workspace_url

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession


def resolve_run_as(job: Any) -> Optional[str]:
    """Resolve the settings identity, falling back to the job creator."""
    settings = getattr(job, "settings", None)
    run_as = getattr(settings, "run_as", None)
    return (
        getattr(run_as, "user_name", None)
        or getattr(run_as, "service_principal_name", None)
        or getattr(job, "creator_user_name", None)
    )


def detect_run_type(settings: Any) -> str:
    """Classify settings in schedule, trigger, continuous, manual order."""
    for field, label in (
        ("schedule", "Scheduled"),
        ("trigger", "Triggered"),
        ("continuous", "Continuous"),
    ):
        if getattr(settings, field, None) is not None:
            return label
    return "Manual"


def pause_status(settings: Any) -> str:
    """Read the active run configuration's pause status, defaulting to UNPAUSED."""
    for field in ("schedule", "trigger", "continuous"):
        config = getattr(settings, field, None)
        if config is not None:
            status = getattr(config, "pause_status", None)
            return getattr(status, "value", status) or "UNPAUSED"
    return "UNPAUSED"


def get_workflows(spark: "SparkSession", user: Optional[str] = None) -> "DataFrame":
    """Return visible jobs, optionally matching their creator or run-as identity."""
    from databricks.sdk import WorkspaceClient
    from pyspark.sql.types import LongType, StringType, StructField, StructType

    host = workspace_url(spark)
    rows = []
    for job in WorkspaceClient().jobs.list():
        creator = getattr(job, "creator_user_name", None)
        run_as = resolve_run_as(job)
        if not matches_user(user, creator, run_as):
            continue
        settings = getattr(job, "settings", None)
        schedule = getattr(settings, "schedule", None)
        job_id = getattr(job, "job_id", None)
        rows.append((
            job_id,
            getattr(settings, "name", None),
            creator,
            run_as,
            detect_run_type(settings),
            pause_status(settings),
            getattr(schedule, "quartz_cron_expression", None),
            format_created_time(getattr(job, "created_time", None)),
            job_link(host, job_id) if job_id is not None else None,
        ))
    schema = StructType([
        StructField("job_id", LongType(), True),
        *[
            StructField(name, StringType(), True)
            for name in (
                "workflow_name", "creator", "run_as", "run_type", "status",
                "cron", "created_on", "job_url",
            )
        ],
    ])
    return spark.createDataFrame(rows, schema)
