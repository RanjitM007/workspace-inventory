# workspace-inventory

Inspect Unity Catalog tables and Databricks jobs (workflows) from a notebook, with direct links and an optional user filter.

[![PyPI version](https://img.shields.io/pypi/v/workspace-inventory)](https://pypi.org/project/workspace-inventory/)
[![Python versions](https://img.shields.io/pypi/pyversions/workspace-inventory)](https://pypi.org/project/workspace-inventory/)
[![License](https://img.shields.io/pypi/l/workspace-inventory)](https://github.com/RanjitM007/workspace-inventory/blob/main/LICENSE)

## Overview

`workspace-inventory` is a small library that returns Spark DataFrames describing what exists in a Databricks workspace:

- **Tables**: every Unity Catalog table visible to the caller, with catalog, schema, table name, table type, owner, and a link to Catalog Explorer.
- **Workflows**: every Databricks job visible to the caller, with creator, run-as identity, run type, status, cron expression, creation time, and a link to the job.
- **Summary**: counts of tables and workflows, with workflow counts grouped by run type and status.

### Features

- Optional user filter: table owner, or job creator / run-as identity. Matching is case-insensitive and partial. Blank or `None` returns everything.
- Direct links to each table and job in your workspace.
- No PySpark dependency. You pass your notebook's `spark` session as an argument.
- Python 3.9+. The only runtime dependency is `databricks-sdk`.

## Installation

```bash
pip install workspace-inventory
```

In a Databricks notebook:

```python
%pip install workspace-inventory
```

Then restart Python in a separate cell:

```python
dbutils.library.restartPython()
```

## Quick start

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

Example output of `summary`:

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

## API reference

| Function | Parameters | Returns |
| --- | --- | --- |
| `get_tables(spark, user=None)` | `spark`: the notebook's Spark session.<br>`user`: optional filter text, matched against the table owner. | Spark DataFrame with columns `catalog`, `schema`, `table`, `table_type`, `owner`, `table_url`. |
| `get_workflows(spark, user=None)` | `spark`: the notebook's Spark session.<br>`user`: optional filter text, matched against the job creator and the run-as identity. | Spark DataFrame with columns `job_id` (long), `workflow_name`, `creator`, `run_as`, `run_type`, `status`, `cron`, `created_on`, `job_url`. All columns except `job_id` are strings. Unavailable values are null. |
| `summary(tables=None, workflows=None)` | `tables`: DataFrame from `get_tables`.<br>`workflows`: DataFrame from `get_workflows`. | Dictionary. Contains a `tables` entry (`total`) and/or a `workflows` entry (`total`, `by_run_type`, `by_status`), only for the DataFrames you pass in. |

`summary` counts whatever DataFrames it receives, so counts reflect any user filter you already applied.

## How it works

**Tables**

- Rows come from `system.information_schema.tables`.
- The `information_schema` schema and the `system`, `samples`, and `__databricks_internal` catalogs are excluded.
- `table_type` is passed through as reported by Unity Catalog.
- `table_url` has the form `https://<workspace_host>/explore/data/<catalog>/<schema>/<table>`.

**Workflows**

- Jobs come from `WorkspaceClient().jobs.list()` in `databricks-sdk`, which uses the SDK's default authentication (including notebook credentials where available).
- `creator` is the job's `creator_user_name`.
- `run_as` is resolved in this order: `settings.run_as.user_name`, then `settings.run_as.service_principal_name`, then `creator_user_name`.
- `run_type` is determined in this order: `Scheduled` (a schedule is set), `Triggered` (a trigger is set), `Continuous` (continuous mode is set), otherwise `Manual`.
- `status` is the `pause_status` of the schedule, trigger, or continuous configuration, defaulting to `UNPAUSED`. It describes the job's configuration, not the outcome of its latest run.
- `cron` is the schedule's Quartz cron expression. It is null for jobs without a schedule.
- `created_on` is the job's creation time formatted as `YYYY-MM-DD HH:MM` in UTC.
- `job_url` has the form `https://<workspace_host>/jobs/<job_id>`.

**Workspace host**

- The host used in links is read from `spark.conf.get("spark.databricks.workspaceUrl")`. An `https://` prefix is added if missing, and any trailing slash is removed.

## Permissions and limitations

- Results are limited to what the calling identity can see. A complete inventory requires appropriate access to the catalogs and jobs involved.
- Authentication and permission errors are not caught. They propagate to the caller.
- The user filter is a case-insensitive substring match on plain text. It is not a regular expression. Table filtering uses the owner only. Job filtering uses the creator and the run-as identity.
- Service principals are matched using the identifier returned by the SDK. Display names are not looked up.
- Table results are a lazy Spark query. Job metadata is collected on the driver before the DataFrame is created.
- `summary` runs Spark actions immediately when called.

## Development

Clone the repository and create a virtual environment.

Windows (CMD):

```bat
git clone https://github.com/RanjitM007/workspace-inventory.git
cd workspace-inventory
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -e ".[dev]"
python -m pytest
python -m build
```

macOS / Linux:

```bash
git clone https://github.com/RanjitM007/workspace-inventory.git
cd workspace-inventory
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
python -m build
```

The tests cover the pure-Python helpers and do not need Spark or Databricks credentials. `python -m build` writes the sdist and wheel to `dist/`.

## Releasing

1. Run the tests locally with `python -m pytest`. The release workflow builds and publishes the package but does not run the tests.
2. Bump `version` in `pyproject.toml`.
3. Commit the change, then create and push a tag that starts with `v`, for example `v0.1.1`.
4. The GitHub Actions workflow `.github/workflows/publish.yml` runs on the tag, builds the package, checks it with `twine check`, and publishes it to PyPI using Trusted Publishing.

PyPI does not allow re-uploading an existing version, so every release needs a new version number.

## License

Released under the MIT License. See [LICENSE](LICENSE).

Author: Ranjit M ([github.com/RanjitM007](https://github.com/RanjitM007))
