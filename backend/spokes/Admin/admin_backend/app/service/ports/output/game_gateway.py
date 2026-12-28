from abc import ABC, abstractmethod
from datetime import datetime

from backend.spokes.Admin.admin_backend.domain.entities.game_model import GameCommitModel, GameIssueModel


class GameGateway(ABC):
    """게임 저장소의 개발 기록을 읽습니다. 저장소를 바꾸지 않습니다."""

    @abstractmethod
    def list_commits(self, since: datetime) -> list[GameCommitModel]:
        """합치지 않은 브랜치까지 모아 최신순으로 반환합니다."""

    @abstractmethod
    def list_issues(self) -> list[GameIssueModel]:
        """이슈와 PR을 최근에 바뀐 순서로 반환합니다."""

    @abstractmethod
    def read_progress(self, ref: str) -> str | None:
        """해당 커밋의 진행 문서를 반환합니다. 없거나 읽지 못하면 None입니다."""
