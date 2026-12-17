"""Step 1: turn whatever the user pastes into an owner and a repository name."""

import re
from dataclasses import dataclass
from urllib.parse import urlparse

# GitHub only allows letters, digits, "-", "_" and "." in owner and repo names.
_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")


class InvalidGitHubUrl(ValueError):
    """Raised when the pasted text is not a GitHub repository link."""


@dataclass(frozen=True)
class RepoRef:
    owner: str
    name: str
    ref: str | None = None  # a branch, tag or commit, if the link pointed at one


def parse_github_url(text: str) -> RepoRef:
    raw = (text or "").strip()
    if not raw:
        raise InvalidGitHubUrl("The link is empty.")

    # "owner/repo" or "github.com/owner/repo" have no scheme: add one so urlparse works.
    if "://" not in raw:
        if raw.lower().startswith(("github.com/", "www.github.com/")):
            raw = "https://" + raw
        else:
            raw = "https://github.com/" + raw

    parsed = urlparse(raw)
    if (parsed.hostname or "").lower() not in {"github.com", "www.github.com"}:
        raise InvalidGitHubUrl("Only github.com links are supported for now.")

    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 2:
        raise InvalidGitHubUrl("The link needs both an owner and a repository name.")

    owner, name = parts[0], parts[1].removesuffix(".git")
    if not _NAME.match(owner) or not _NAME.match(name):
        raise InvalidGitHubUrl("The owner or repository name has characters GitHub doesn't use.")

    # Links like github.com/owner/repo/tree/dev point at a branch.
    ref = parts[3] if len(parts) >= 4 and parts[2] == "tree" else None
    return RepoRef(owner=owner, name=name, ref=ref)
