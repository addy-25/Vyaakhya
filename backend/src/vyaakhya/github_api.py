"""Step 2: ask GitHub's API which exact commit a pasted link points to.

Why a commit? Branches move: "main" today is not "main" tomorrow. Everything Vyaakhya
shows later is tied to one commit, so explanations never mix two versions of the code.
"""

import os
import re
from dataclasses import dataclass

import httpx

from vyaakhya.github_url import RepoRef

API_URL = "https://api.github.com"
_SHA = re.compile(r"^[0-9a-f]{40}$")


class GitHubError(Exception):
    """A problem talking to GitHub, with a message we can show the user."""

    status_code = 502  # the HTTP status our API will answer with


class RepoNotFound(GitHubError):
    status_code = 404


class RefNotFound(GitHubError):
    status_code = 404


class RateLimited(GitHubError):
    status_code = 503


@dataclass(frozen=True)
class ResolvedRepo:
    owner: str
    name: str
    description: str | None
    default_branch: str
    ref: str  # the branch, tag or commit we used
    commit_sha: str  # the exact 40-character commit id


def _make_client() -> httpx.Client:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "vyaakhya"}
    # Optional: a token raises GitHub's limit from 60 to 5,000 requests an hour.
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.Client(base_url=API_URL, headers=headers, timeout=15)


def _get(client: httpx.Client, path: str) -> httpx.Response:
    try:
        resp = client.get(path)
    except httpx.HTTPError as exc:
        raise GitHubError("We couldn't reach GitHub. Check your internet connection.") from exc
    if resp.status_code in (403, 429) and resp.headers.get("x-ratelimit-remaining") == "0":
        raise RateLimited("GitHub's hourly request limit is used up. Try again later.")
    return resp


def resolve_commit(repo: RepoRef, client: httpx.Client | None = None) -> ResolvedRepo:
    """Look up the repo, pick the branch, and return the commit it points to right now."""
    client = client or _make_client()

    # 1. Does the repository exist, and what is its default branch?
    resp = _get(client, f"/repos/{repo.owner}/{repo.name}")
    if resp.status_code == 404:
        # GitHub answers 404 for private repos too, so we can't tell them apart.
        raise RepoNotFound(f"github.com/{repo.owner}/{repo.name} doesn't exist or is private.")
    if resp.status_code != 200:
        raise GitHubError(f"GitHub answered with an unexpected status ({resp.status_code}).")
    info = resp.json()

    # 2. Which ref? The one in the link, or else the default branch.
    ref = repo.ref or info["default_branch"]

    # 3. Turn the ref into a commit id (a full commit id is already one).
    if _SHA.match(ref):
        sha = ref
    else:
        resp = _get(client, f"/repos/{repo.owner}/{repo.name}/commits/{ref}")
        if resp.status_code in (404, 422):
            raise RefNotFound(f"The branch or tag '{ref}' doesn't exist in this repository.")
        if resp.status_code != 200:
            raise GitHubError(f"GitHub answered with an unexpected status ({resp.status_code}).")
        sha = resp.json()["sha"]

    return ResolvedRepo(
        owner=info["owner"]["login"],
        name=info["name"],
        description=info.get("description"),
        default_branch=info["default_branch"],
        ref=ref,
        commit_sha=sha,
    )
