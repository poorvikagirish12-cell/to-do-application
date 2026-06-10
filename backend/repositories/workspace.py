from backend.repositories.base import BaseRepository
from backend.models.domain import Workspace
from backend.schemas.domain import WorkspaceCreate, WorkspaceUpdate

class WorkspaceRepository(BaseRepository[Workspace, WorkspaceCreate, WorkspaceUpdate]):
    pass

workspace_repo = WorkspaceRepository(Workspace)
