from abc import ABC, abstractmethod

from backend.spokes.Admin.admin_backend.app.service.dtos.game_report_dto import GameReportDto


class GameReportUseCase(ABC):
    @abstractmethod
    def get_report(self) -> GameReportDto: ...
