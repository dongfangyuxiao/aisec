from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    code: str
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str
    code: str
    description: str | None = None
    status: str = "active"


class AssetCreate(BaseModel):
    project_id: int
    name: str
    type: str
    endpoint: str | None = None
    repo_url: str | None = None
    image_ref: str | None = None
    tags: str | None = None


class AssetUpdate(BaseModel):
    project_id: int
    name: str
    type: str
    endpoint: str | None = None
    repo_url: str | None = None
    image_ref: str | None = None
    tags: str | None = None


class DatasetCreate(BaseModel):
    project_id: int | None = None
    name: str
    type: str
    source: str | None = None
    description: str | None = None
    storage_ref: str | None = None


class DatasetUpdate(BaseModel):
    project_id: int | None = None
    name: str
    type: str
    source: str | None = None
    description: str | None = None
    storage_ref: str | None = None


class BenchmarkCreate(BaseModel):
    project_id: int | None = None
    name: str
    category: str
    default_engine: str
    description: str | None = None


class BenchmarkUpdate(BaseModel):
    project_id: int | None = None
    name: str
    category: str
    default_engine: str
    description: str | None = None


class TestPlanCreate(BaseModel):
    project_id: int
    name: str
    description: str | None = None
    asset_ids: list[int]
    benchmark_ids: list[int]
    engine_scope: list[str]


class TestPlanUpdate(BaseModel):
    project_id: int
    name: str
    description: str | None = None
    asset_ids: list[int]
    benchmark_ids: list[int]
    engine_scope: list[str]
    status: str = "active"


class RunCreate(BaseModel):
    trigger_type: str = "manual"


class FindingStatusUpdate(BaseModel):
    status: str
