"""A new installation starts with most connections blank. A feed whose source is
not connected yet must say so (or simply leave that part out); it must never
crash the page.

The sourcing app's three paths are the trap: a blank path is the current
folder, which exists, so "does the file exist?" is the wrong question."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from isadash import cache

# every feed that reads the sourcing app's database, master sheet or groups file
FEEDS = [
    "/api/home", "/api/home_trends", "/api/home_daily", "/api/formleads",
    "/api/team_overview", "/api/teammetrics", "/api/sources", "/api/source_revenue",
    "/api/source_revenue_overview", "/api/marketing/spend_windows",
    "/api/marketing/bysource", "/api/marketing/forms_history",
]


@pytest.fixture()
def no_sourcing_app(app, override_settings):
    override_settings(formleads_db="", sourcing_master="", sourcing_groups="")
    cache.clear()
    yield TestClient(app.app, raise_server_exceptions=False)
    cache.clear()


@pytest.mark.parametrize("path", FEEDS)
def test_feed_survives_a_sourcing_app_that_is_not_connected(no_sourcing_app, path):
    r = no_sourcing_app.get(path)
    assert r.status_code != 500, f"{path} crashed with the sourcing app's settings blank"


def test_form_conversion_says_it_is_not_set_up(no_sourcing_app):
    r = no_sourcing_app.get("/api/formleads")
    assert "not set up" in r.text
