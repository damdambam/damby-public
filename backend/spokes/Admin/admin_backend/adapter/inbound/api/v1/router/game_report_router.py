from fastapi import APIRouter, Depends, HTTPException

from backend.shared.auth.adapter.inbound.api.v1.dependency.session_dependency import verify_admin_user
from backend.shared.auth.app.service.dtos.login_dto import SessionUserDto
from backend.spokes.Admin.admin_backend.adapter.inbound.api.v1.schema.game_report_schema import GameReportResponse
from backend.spokes.Admin.admin_backend.adapter.outbound.github.github_game_gateway import GithubGameGateway
from backend.spokes.Admin.admin_backend.app.service.exceptions.game_report_exception import GameReportError
from backend.spokes.Admin.admin_backend.app.service.ports.input.game_report_use_case import GameReportUseCase
from backend.spokes.Admin.admin_backend.app.service.use_cases.game_report_interactor import GameReportInteractor

router = APIRouter()
game_report_use_case: GameReportUseCase = GameReportInteractor(GithubGameGateway())


@router.get("/admin/game-report", response_model=GameReportResponse)
def get_game_report(user: SessionUserDto = Depends(verify_admin_user)):
    try:
        return game_report_use_case.get_report()
    except GameReportError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
