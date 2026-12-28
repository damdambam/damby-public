from dataclasses import dataclass
from datetime import datetime


@dataclass
class GameCommitDto:
    sha: str
    title: str
    details: list[str]
    author: str
    committed_at: datetime
    url: str


@dataclass
class GameIssueDto:
    number: int
    title: str
    is_open: bool
    is_pull_request: bool
    updated_at: datetime
    url: str


@dataclass
class GameReportDto:
    period_start: datetime
    period_end: datetime
    # 보고 시간(전날 18시~아침 7시) 안의 변경입니다.
    commits: list[GameCommitDto]
    changed_issues: list[GameIssueDto]
    open_issues: list[GameIssueDto]
    # 진행 문서를 읽지 못하면 None입니다.
    next_tasks: list[str] | None
    # 보고 시간과 관계없이 최근 일주일의 커밋입니다.
    recent_commits: list[GameCommitDto]
