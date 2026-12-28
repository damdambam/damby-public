import os
from datetime import datetime

import httpx

from backend.spokes.Admin.admin_backend.app.service.exceptions.game_report_exception import GameReportConnectionError
from backend.spokes.Admin.admin_backend.app.service.ports.output.game_gateway import GameGateway
from backend.spokes.Admin.admin_backend.domain.entities.game_model import GameCommitModel, GameIssueModel

GAME_REPOSITORY = "damdambam/Game-Projects"
PROGRESS_PATH = "saju_cafe/docs/PROGRESS.md"
API_URL = f"https://api.github.com/repos/{GAME_REPOSITORY}"
# 공개 저장소라 없어도 됩니다. 넣으면 GitHub 요청 한도가 시간당 60번에서 5,000번으로 늘어납니다.
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


class GithubGameGateway(GameGateway):
    def list_commits(self, since: datetime) -> list[GameCommitModel]:
        commits: dict[str, GameCommitModel] = {}
        for branch in self._get("/branches", {"per_page": 100}):
            params = {"sha": branch["commit"]["sha"], "since": since.isoformat(), "per_page": 100}
            for item in self._get("/commits", params):
                commits[item["sha"]] = GameCommitModel(
                    sha=item["sha"],
                    message=item["commit"]["message"],
                    author=item["commit"]["author"]["name"],
                    committed_at=datetime.fromisoformat(item["commit"]["committer"]["date"]),
                    url=item["html_url"],
                )
        return sorted(commits.values(), key=lambda commit: commit.committed_at, reverse=True)

    def list_issues(self) -> list[GameIssueModel]:
        params = {"state": "all", "sort": "updated", "direction": "desc", "per_page": 100}
        return [
            GameIssueModel(
                number=item["number"],
                title=item["title"],
                is_open=item["state"] == "open",
                is_pull_request="pull_request" in item,
                updated_at=datetime.fromisoformat(item["updated_at"]),
                url=item["html_url"],
            )
            for item in self._get("/issues", params)
        ]

    def read_progress(self, ref: str) -> str | None:
        try:
            res = httpx.get(
                f"https://raw.githubusercontent.com/{GAME_REPOSITORY}/{ref}/{PROGRESS_PATH}", timeout=10.0
            )
        except httpx.HTTPError:
            return None
        return res.text if res.status_code == 200 else None

    @staticmethod
    def _get(path: str, params: dict[str, str | int]) -> list[dict]:
        headers = {"Accept": "application/vnd.github+json"}
        if GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
        try:
            res = httpx.get(f"{API_URL}{path}", headers=headers, params=params, timeout=10.0)
        except httpx.HTTPError as exc:
            raise GameReportConnectionError("GitHub에 연결할 수 없습니다.") from exc
        if res.status_code in (403, 429):
            raise GameReportConnectionError("GitHub 요청 한도를 넘었습니다. 잠시 후 다시 시도해 주세요.")
        if res.status_code != 200:
            raise GameReportConnectionError("게임 개발 기록을 불러오지 못했습니다.")
        return res.json()
