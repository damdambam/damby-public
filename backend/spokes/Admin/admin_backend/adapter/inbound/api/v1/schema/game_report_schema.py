from datetime import datetime

from pydantic import BaseModel


class GameCommitResponse(BaseModel):
    sha: str
    title: str
    details: list[str]
    author: str
    committed_at: datetime
    url: str


class GameIssueResponse(BaseModel):
    number: int
    title: str
    is_open: bool
    is_pull_request: bool
    updated_at: datetime
    url: str


class GameReportResponse(BaseModel):
    period_start: datetime
    period_end: datetime
    commits: list[GameCommitResponse]
    changed_issues: list[GameIssueResponse]
    open_issues: list[GameIssueResponse]
    next_tasks: list[str] | None
    recent_commits: list[GameCommitResponse]
