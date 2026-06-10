from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.domain import Workspace, WorkspaceCreate, WorkspaceUpdate
from backend.repositories import workspace_repo

router = APIRouter(prefix="/workspaces", tags=["workspaces"])

@router.get("/", response_model=List[Workspace])
def read_workspaces(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return workspace_repo.get_multi(db, skip=skip, limit=limit)

@router.post("/", response_model=Workspace)
def create_workspace(workspace_in: WorkspaceCreate, db: Session = Depends(get_db)):
    return workspace_repo.create(db, obj_in=workspace_in)

@router.get("/{workspace_id}", response_model=Workspace)
def read_workspace(workspace_id: int, db: Session = Depends(get_db)):
    workspace = workspace_repo.get(db, id=workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace

@router.put("/{workspace_id}", response_model=Workspace)
def update_workspace(workspace_id: int, workspace_in: WorkspaceUpdate, db: Session = Depends(get_db)):
    workspace = workspace_repo.get(db, id=workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace_repo.update(db, db_obj=workspace, obj_in=workspace_in)

@router.delete("/{workspace_id}", response_model=Workspace)
def delete_workspace(workspace_id: int, db: Session = Depends(get_db)):
    workspace = workspace_repo.get(db, id=workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace_repo.remove(db, id=workspace_id)
