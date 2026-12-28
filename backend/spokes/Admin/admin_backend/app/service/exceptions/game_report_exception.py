class GameReportError(Exception):
    """사용자에게 그대로 보여줄 수 있는 게임 개발 보고 오류입니다."""


class GameReportConnectionError(GameReportError):
    """GitHub에서 개발 기록을 읽지 못했습니다."""
