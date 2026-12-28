from dataclasses import dataclass
from datetime import datetime


@dataclass
class GameCommitModel:
    sha: str
    message: str
    author: str
    committed_at: datetime
    url: str


@dataclass
class GameIssueModel:
    number: int
    title: str
    is_open: bool
    is_pull_request: bool
    updated_at: datetime
    url: str
