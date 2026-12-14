from enum import Enum
from types import SimpleNamespace as Obj

import pytest

from workspace_inventory.workflows import detect_run_type, pause_status, resolve_run_as


@pytest.mark.parametrize("field, expected", [
    ("schedule", "Scheduled"), ("trigger", "Triggered"),
    ("continuous", "Continuous"),
])
def test_run_type(field, expected):
    assert detect_run_type(Obj(**{field: Obj()})) == expected


def test_missing_settings_and_run_type_precedence():
    assert detect_run_type(None) == "Manual"
    assert detect_run_type(Obj()) == "Manual"
    assert detect_run_type(Obj(schedule=Obj(), trigger=Obj())) == "Scheduled"


@pytest.mark.parametrize("identity, expected", [
    (Obj(user_name="alice", service_principal_name="sp"), "alice"),
    (Obj(service_principal_name="sp"), "sp"),
    (Obj(user_name=""), "creator"),
    (None, "creator"),
])
def test_run_as(identity, expected):
    job = Obj(settings=Obj(run_as=identity), creator_user_name="creator")
    assert resolve_run_as(job) == expected


def test_run_as_without_settings():
    assert resolve_run_as(Obj(creator_user_name="creator")) == "creator"
    assert resolve_run_as(Obj()) is None


@pytest.mark.parametrize("field", ["schedule", "trigger", "continuous"])
def test_pause_status(field):
    class Status(Enum):
        PAUSED = "PAUSED"

    assert pause_status(Obj(**{field: Obj(pause_status=Status.PAUSED)})) == "PAUSED"
    assert pause_status(Obj(**{field: Obj(pause_status="PAUSED")})) == "PAUSED"
    assert pause_status(Obj(**{field: Obj()})) == "UNPAUSED"
    assert pause_status(None) == "UNPAUSED"
