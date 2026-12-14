"""Unity Catalog table inventory."""

from typing import TYPE_CHECKING, Optional

from .filters import normalize_user
from .utils import workspace_url

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession


def get_tables(spark: "SparkSession", user: Optional[str] = None) -> "DataFrame":
    """Return visible Unity Catalog tables, optionally filtered by owner."""
    from pyspark.sql import functions as F

    tables = spark.sql(
        """
        SELECT table_catalog AS catalog, table_schema AS schema,
               table_name AS table, table_type, table_owner AS owner
        FROM system.information_schema.tables
        WHERE table_schema <> 'information_schema'
          AND table_catalog NOT IN ('system', 'samples', '__databricks_internal')
        """
    )
    needle = normalize_user(user)
    if needle is not None:
        tables = tables.filter(F.lower(F.col("owner")).contains(needle))
    return tables.withColumn(
        "table_url",
        F.concat(
            F.lit(workspace_url(spark) + "/explore/data/"),
            F.col("catalog"), F.lit("/"),
            F.col("schema"), F.lit("/"), F.col("table"),
        ),
    )
