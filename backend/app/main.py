from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    assets, benchmarks, dashboard, datasets, findings,
    health, projects, reports, runs, test_plans,
    ai_infra_guard, ai_infra_guard_config
)
from app.core.config import settings
from app.core.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="AI 安全评估平台 - 集成 AI-Infra-Guard 能力",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(',') if origin.strip()],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# 健康检查
app.include_router(health.router)

# API 路由
app.include_router(projects.router, prefix=settings.api_prefix)
app.include_router(assets.router, prefix=settings.api_prefix)
app.include_router(dashboard.router, prefix=settings.api_prefix)
app.include_router(datasets.router, prefix=settings.api_prefix)
app.include_router(benchmarks.router, prefix=settings.api_prefix)
app.include_router(test_plans.router, prefix=settings.api_prefix)
app.include_router(runs.router, prefix=settings.api_prefix)
app.include_router(findings.router, prefix=settings.api_prefix)
app.include_router(reports.router, prefix=settings.api_prefix)

# AI-Infra-Guard 路由
app.include_router(ai_infra_guard.router, prefix=settings.api_prefix)
app.include_router(ai_infra_guard_config.router, prefix=settings.api_prefix)
