"""The web API. The browser UI talks to these endpoints."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from vyaakhya.github_url import InvalidGitHubUrl, parse_github_url

app = FastAPI(title="Vyaakhya API")

# The UI runs on port 3000 and the API on port 8000. Browsers block calls between
# different ports unless the API says it's allowed: that's what CORS is.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class LinkIn(BaseModel):
    url: str


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/parse-link")
def parse_link(body: LinkIn) -> dict:
    try:
        ref = parse_github_url(body.url)
    except InvalidGitHubUrl as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"owner": ref.owner, "name": ref.name, "ref": ref.ref}
