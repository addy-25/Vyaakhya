"""Tests for step 2. They never touch the real GitHub: a fake GitHub answers instead.

httpx.MockTransport lets us decide what "GitHub" replies to each request, so the tests
are fast, work offline, and can try error cases on purpose.
"""

import httpx
import pytest

from vyaakhya.github_api import RefNotFound, RepoNotFound, resolve_commit
from vyaakhya.github_url import RepoRef

SHA = "a" * 40
REPO_INFO = {
    "name": "fastapi",
    "owner": {"login": "fastapi"},
    "description": "FastAPI framework",
    "default_branch": "master",
}


def fake_github(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path == "/repos/fastapi/fastapi":
        return httpx.Response(200, json=REPO_INFO)
    if path == "/repos/fastapi/fastapi/commits/master":
        return httpx.Response(200, json={"sha": SHA})
    return httpx.Response(404, json={"message": "Not Found"})


@pytest.fixture
def client():
    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(fake_github))


def test_uses_default_branch(client):
    result = resolve_commit(RepoRef("fastapi", "fastapi"), client)
    assert result.ref == "master"
    assert result.commit_sha == SHA


def test_full_commit_id_needs_no_lookup(client):
    other = "b" * 40
    assert resolve_commit(RepoRef("fastapi", "fastapi", other), client).commit_sha == other


def test_missing_repo(client):
    with pytest.raises(RepoNotFound):
        resolve_commit(RepoRef("nobody", "nothing"), client)


def test_missing_branch(client):
    with pytest.raises(RefNotFound):
        resolve_commit(RepoRef("fastapi", "fastapi", "no-such-branch"), client)
