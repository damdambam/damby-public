import re
import time
from datetime import datetime, timedelta, timezone

from backend.spokes.Admin.admin_backend.app.service.dtos.game_report_dto import (
    GameCommitDto,
    GameIssueDto,
    GameReportDto,
)
from backend.spokes.Admin.admin_backend.app.service.ports.input.game_report_use_case import GameReportUseCase
from backend.spokes.Admin.admin_backend.app.service.ports.output.game_gateway import GameGateway
from backend.spokes.Admin.admin_backend.domain.entities.game_model import GameCommitModel, GameIssueModel

KST = timezone(timedelta(hours=9))
REPORT_HOUR = 7
# 전날 18시부터 아침 7시까지입니다.
REPORT_LENGTH = timedelta(hours=13)
RECENT_DAYS = timedelta(days=7)
# GitHub 요청 한도를 아끼려고 같은 결과를 잠시 다시 씁니다.
CACHE_SECONDS = 600
NEXT_TASKS_HEADING = "## 다음 할 일"


class GameReportInteractor(GameReportUseCase):
    def __init__(self, gateway: GameGateway):
        self.gateway = gateway
        self.cached: tuple[float, GameReportDto] | None = None

    def get_report(self) -> GameReportDto:
        if self.cached and time.monotonic() - self.cached[0] < CACHE_SECONDS:
            return self.cached[1]
        report = self._build_report(datetime.now(KST))
        self.cached = (time.monotonic(), report)
        return report

    def _build_report(self, now: datetime) -> GameReportDto:
        end = now.replace(hour=REPORT_HOUR, minute=0, second=0, microsecond=0)
        if now < end:
            end -= timedelta(days=1)
        start = end - REPORT_LENGTH

        commits = self.gateway.list_commits(now - RECENT_DAYS)
        issues = self.gateway.list_issues()
        progress = self.gateway.read_progress(commits[0].sha if commits else "HEAD")
        return GameReportDto(
            period_start=start,
            period_end=end,
            commits=[self._to_commit(commit) for commit in commits if start <= commit.committed_at < end],
            changed_issues=[self._to_issue(issue) for issue in issues if start <= issue.updated_at < end],
            open_issues=[self._to_issue(issue) for issue in issues if issue.is_open and not issue.is_pull_request],
            next_tasks=self._parse_next_tasks(progress),
            recent_commits=[self._to_commit(commit) for commit in commits],
        )

    @staticmethod
    def _to_commit(commit: GameCommitModel) -> GameCommitDto:
        title, *body = commit.message.splitlines()
        return GameCommitDto(
            sha=commit.sha[:7],
            title=title,
            details=[line[2:].strip() for line in body if line.startswith("- ")],
            author=commit.author,
            committed_at=commit.committed_at,
            url=commit.url,
        )

    @staticmethod
    def _to_issue(issue: GameIssueModel) -> GameIssueDto:
        return GameIssueDto(**vars(issue))

    @staticmethod
    def _parse_next_tasks(progress: str | None) -> list[str] | None:
        """진행 문서의 '다음 할 일' 번호 목록에서 끝나지 않은 일만 고릅니다."""
        if progress is None or NEXT_TASKS_HEADING not in progress:
            return None
        section = progress.split(NEXT_TASKS_HEADING, 1)[1].split("\n## ", 1)[0]
        tasks = re.findall(r"^\d+\w*\. +(.+)$", section, re.MULTILINE)
        return [task.strip() for task in tasks if not task.startswith("(완료")]
