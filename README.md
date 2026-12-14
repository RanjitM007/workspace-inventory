# workspace_inventory

A small Python 3.9+ package for inspecting Unity Catalog tables and Databricks
workflows. Supply your notebook's `spark` session; PySpark is not an installation
dependency. `databricks-sdk` is the only runtime dependency.

## Build and test on Windows CMD

Run these commands from the project folder with Python 3.9+ installed:

```bat
cd /d "C:\Users\66807\Downloads\pyp package"
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -e ".[dev]"
python -m pytest
python -m build --wheel
```

The wheel is `dist\workspace_inventory-0.1.0-py3-none-any.whl`. Tests cover
pure-Python helpers and do not require Spark or Databricks credentials.

## Install on Databricks

Upload the wheel to a Unity Catalog Volume accessible to your notebook. Replace
the placeholders below with your catalog, schema, and volume, and run in a
notebook cell:

```python
%pip install /Volumes/<catalog>/<schema>/<volume>/workspace_inventory-0.1.0-py3-none-any.whl
```

Restart Python in a separate cell, then run the usage example:

```python
dbutils.library.restartPython()
```

## Notebook usage

```python
from workspace_inventory import get_tables, get_workflows, summary

dbutils.widgets.text("user_email", "", "User email or name (blank = all)")
user_email = dbutils.widgets.get("user_email")

tables = get_tables(spark, user=user_email)
workflows = get_workflows(spark, user=user_email)

display(tables)
display(workflows)
print(summary(tables=tables, workflows=workflows))
```

Omit `user`, pass `None`, or pass blank/whitespace text to return all visible
items. Otherwise, matching is case-insensitive and partial, using table owner
or either workflow creator/run-as identity. Filter text is treated literally.
Service principal identifiers are matched as returned by the SDK; display names
are not looked up.

## Public API

- `get_tables(spark, user=None) -> DataFrame`: columns `catalog`, `schema`,
  `table`, `table_type`, `owner`, `table_url`.
- `get_workflows(spark, user=None) -> DataFrame`: columns `job_id` (long),
  `workflow_name`, `creator`, `run_as`, `run_type`, `status`, `cron`,
  `created_on`, `job_url`. Other columns are strings; unavailable values are null.
- `summary(tables=None, workflows=None) -> dict`: counts only the supplied
  DataFrames. Counts reflect any filtering already applied.

Example summary shape:

```python
{
    "tables": {"total": 12},
    "workflows": {
        "total": 3,
        "by_run_type": {"Scheduled": 2, "Manual": 1},
        "by_status": {"UNPAUSED": 2, "PAUSED": 1},
    },
}
```

Table metadata comes from `system.information_schema.tables`, excluding the
`information_schema` schema and the `system`, `samples`, and
`__databricks_internal` catalogs. Table results preserve the source metadata's
table types. Links use `/explore/data/<catalog>/<schema>/<table>`.

Workflows come from the paginated iterator `WorkspaceClient().jobs.list()`.
Run-as resolution checks `settings.run_as.user_name`, then
`settings.run_as.service_principal_name`, then `creator_user_name`.
Run types are detected in this order: Scheduled, Triggered, Continuous, Manual.
`status` is the configuration's pause status, defaulting to `UNPAUSED`; it does
not describe the latest job run. `cron` is populated only for schedules.
`created_on` formats epoch milliseconds as `YYYY-MM-DD HH:MM` in UTC.
Workflow links use `/jobs/<job_id>`.

Both inventories use `spark.conf.get("spark.databricks.workspaceUrl")` for link
hosts. The SDK uses its default authentication, including notebook credentials
when available. Results are limited to metadata and jobs visible to the caller;
complete workspace inventory requires appropriate access. Authentication and
permission errors propagate to the caller. Table reads are lazy Spark queries;
workflow metadata is collected on the driver before creating the DataFrame.
