"""Settings -> Software Management checks only the servers and apps listed in
config/software.json. A new install lists none, and must still get a useful page:
the dashboard's own connection checks, with no attempt to reach any server."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from isadash import software

ROOT = Path(__file__).resolve().parents[1]
LIVE = [{"name": "Genesys", "status": "ok", "note": "made-up live check"}]


@pytest.fixture()
def registry(app, tmp_path, monkeypatch):
    """A registry file in a temp folder, no live checks, and no SSH (every call recorded)."""
    f = tmp_path / "software.json"
    calls: list[tuple[str, str]] = []

    def fake_ssh(settings, host, command, timeout=40):
        calls.append((host, command))
        return {"reachable": False, "error": "test: no servers are reached"}

    monkeypatch.setattr(software, "REGISTRY_FILE", f)
    monkeypatch.setattr(software, "live_isdash_connections", lambda settings, now: list(LIVE))
    monkeypatch.setattr(software, "_ssh", fake_ssh)
    return f, calls, app._settings


def test_the_shipped_file_lists_no_servers_and_a_valid_example():
    cfg = json.loads((ROOT / "config" / "software.json").read_text(encoding="utf-8"))
    assert cfg["servers"] == []
    keys = {a["key"] for a in software.APPS}
    for srv in cfg["_example"]["servers"]:
        assert set(srv["apps"]) <= keys


def test_no_servers_shows_only_the_dashboards_own_checks(registry):
    _f, calls, settings = registry                     # the file does not exist
    out = software.collect(settings)
    assert out["hosts"] == {}
    assert [a["key"] for a in out["apps"]] == ["isdash"]
    card = out["apps"][0]
    assert card["connections"] == LIVE and card["status"] == "ok"
    assert "config/software.json" in " ".join(card["notes"])
    assert calls == []


def test_listed_servers_and_apps_are_the_only_ones_checked(registry):
    f, calls, settings = registry
    f.write_text(json.dumps({"servers": [{"address": "192.0.2.50", "name": "Dashboard server",
                                          "apps": ["isdash", "sourcing"]}]}), encoding="utf-8")
    out = software.collect(settings)
    assert list(out["hosts"]) == ["192.0.2.50"]
    assert [a["key"] for a in out["apps"]] == ["isdash", "sourcing"]
    assert all(a["host"] == "192.0.2.50" for a in out["apps"])
    assert calls == [("192.0.2.50", "status")]
    assert "setup_error" not in out


def test_an_unknown_app_key_is_named_on_the_page(registry):
    f, _calls, settings = registry
    f.write_text(json.dumps({"servers": [{"address": "192.0.2.50", "apps": ["sourcing", "crm"]}]}),
                 encoding="utf-8")
    out = software.collect(settings)
    assert [a["key"] for a in out["apps"]] == ["isdash", "sourcing"]     # own checks always shown
    assert "crm" in out["setup_error"]


def test_a_broken_file_is_reported_not_crashed(registry):
    f, calls, settings = registry
    f.write_text("{ not json", encoding="utf-8")
    out = software.collect(settings)
    assert [a["key"] for a in out["apps"]] == ["isdash"]
    assert "not valid JSON" in " ".join(out["apps"][0]["notes"])
    assert calls == []


@pytest.mark.parametrize("text, says", [
    ('[{"address": "192.0.2.50"}]', "one {...} object"),
    ('{"servers": "192.0.2.50"}', '"servers" must be a list'),
    ('{"servers": ["192.0.2.50"]}', "server 1 must be"),
    ('{"servers": [{"apps": ["isdash"]}]}', "server 1 has no address"),
    ('{"servers": [{"address": "192.0.2.50", "apps": "isdash"}]}', '"apps" must be a list'),
    ('{"servers": [{"address": "192.0.2.50", "apps": [{"key": "isdash"}]}]}', "unknown app"),
])
def test_a_badly_shaped_file_is_explained_on_the_page(registry, text, says):
    f, _calls, settings = registry
    f.write_text(text, encoding="utf-8")
    out = software.collect(settings)                          # never a crash (a 500 on the page)
    problem = out.get("setup_error") or " ".join(out["apps"][0]["notes"])
    assert says in problem
    assert any(a["key"] == "isdash" for a in out["apps"])
    assert software.run_action(settings, "sourcing.source_now")["ok"] is False


def test_the_dashboards_own_checks_stay_when_it_is_not_listed(registry):
    f, calls, settings = registry
    f.write_text(json.dumps({"servers": [{"address": "192.0.2.50", "apps": ["sourcing"]}]}), encoding="utf-8")
    out = software.collect(settings)
    assert [a["key"] for a in out["apps"]] == ["isdash", "sourcing"]
    assert out["apps"][0]["connections"] == LIVE and out["apps"][0]["host"] == ""


def test_an_app_listed_on_two_servers_is_refused(registry):
    f, calls, settings = registry
    f.write_text(json.dumps({"servers": [{"address": "192.0.2.50", "apps": ["sourcing"]},
                                         {"address": "192.0.2.60", "apps": ["sourcing"]}]}), encoding="utf-8")
    out = software.collect(settings)
    assert [a["host"] for a in out["apps"] if a["key"] == "sourcing"] == ["192.0.2.50"]
    assert "two servers" in out["setup_error"]


def test_actions_reach_only_apps_that_are_listed(registry):
    f, calls, settings = registry
    assert software.run_action(settings, "sourcing.source_now")["ok"] is False
    assert calls == []
    f.write_text(json.dumps({"servers": [{"address": "192.0.2.50", "apps": ["sourcing"]}]}), encoding="utf-8")
    software.run_action(settings, "sourcing.source_now")
    assert calls == [("192.0.2.50", "run sourcing.source_now")]
