from types import SimpleNamespace
from unittest.mock import Mock

from workspace_inventory.utils import (
    format_created_time, job_link, table_link, workspace_url,
)


def test_links_normalize_host():
    assert table_link("https://example.databricks.com/", "cat", "sch", "tbl") == (
        "https://example.databricks.com/explore/data/cat/sch/tbl"
    )
    assert job_link("example.databricks.com", 123) == (
        "https://example.databricks.com/jobs/123"
    )


def test_workspace_host_comes_from_spark():
    conf = Mock()
    conf.get.return_value = "example.databricks.com"
    assert workspace_url(SimpleNamespace(conf=conf)) == "https://example.databricks.com"
    conf.get.assert_called_once_with("spark.databricks.workspaceUrl")


def test_epoch_milliseconds_are_utc():
    assert format_created_time(60_000) == "1970-01-01 00:01"
    assert format_created_time(0) == "1970-01-01 00:00"
    assert format_created_time(None) is None
