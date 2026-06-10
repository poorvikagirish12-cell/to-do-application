from backend.repositories.base import BaseRepository
from backend.models.domain import Tracker
from backend.schemas.domain import TrackerCreate, TrackerUpdate

class TrackerRepository(BaseRepository[Tracker, TrackerCreate, TrackerUpdate]):
    pass

tracker_repo = TrackerRepository(Tracker)
