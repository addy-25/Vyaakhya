import pytest

from vyaakhya.github_url import InvalidGitHubUrl, RepoRef, parse_github_url


@pytest.mark.parametrize(
    "pasted",
    [
        "https://github.com/fastapi/fastapi",
        "github.com/fastapi/fastapi",
        "fastapi/fastapi",
        "https://github.com/fastapi/fastapi.git",
        "  https://www.github.com/fastapi/fastapi/  ",
    ],
)
def test_common_forms(pasted):
    assert parse_github_url(pasted) == RepoRef("fastapi", "fastapi")


def test_branch_link():
    assert parse_github_url("https://github.com/fastapi/fastapi/tree/dev").ref == "dev"


@pytest.mark.parametrize("bad", ["", "https://gitlab.com/a/b", "https://github.com/onlyowner"])
def test_rejects_bad_links(bad):
    with pytest.raises(InvalidGitHubUrl):
        parse_github_url(bad)
