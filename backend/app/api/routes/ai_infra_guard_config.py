"""
AI-Infra-Guard 配置管理 API

提供扫描参数配置、API Key 管理、扫描模板等功能
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
# from app.core.auth import get_current_user

# 临时移除认证依赖
def get_current_user():
    return {"id": 1, "username": "admin"}

router = APIRouter(prefix="/ai-infra-guard/config", tags=["AI Infra Guard Config"])


# ========== 请求/响应模型 ==========

class ScanConfig(BaseModel):
    """扫描配置"""
    name: str = Field(..., description="配置名称")
    scan_type: str = Field(..., description="扫描类型: ai_infra/mcp/agent/prompt")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="扫描参数")
    description: Optional[str] = Field(None, description="配置描述")
    is_default: bool = Field(default=False, description="是否为默认配置")


class APIKeyConfig(BaseModel):
    """API Key 配置"""
    name: str = Field(..., description="Key 名称")
    service: str = Field(..., description="服务类型: openai/deepseek/custom")
    api_key: str = Field(..., description="API Key")
    endpoint: Optional[str] = Field(None, description="自定义端点")
    model: Optional[str] = Field(None, description="默认模型")


class ScanTemplate(BaseModel):
    """扫描模板"""
    name: str = Field(..., description="模板名称")
    scan_types: List[str] = Field(..., description="包含的扫描类型")
    configs: Dict[str, Dict] = Field(..., description="各扫描类型的配置")
    description: Optional[str] = Field(None, description="模板描述")


# ========== 扫描配置管理 ==========

@router.get("/scan-configs")
async def list_scan_configs(
    scan_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    列出所有扫描配置
    """
    # 这里应该从数据库读取，简化示例直接返回预设配置
    configs = {
        "ai_infra": [
            {
                "name": "快速扫描",
                "scan_type": "ai_infra",
                "parameters": {
                    "timeout": 60,
                    "rate_limit": 100,
                    "max_redirects": 3
                },
                "description": "快速扫描模式，适合大批量目标",
                "is_default": False
            },
            {
                "name": "深度扫描",
                "scan_type": "ai_infra",
                "parameters": {
                    "timeout": 300,
                    "rate_limit": 50,
                    "max_redirects": 5,
                    "enable_version_detection": True
                },
                "description": "深度扫描模式，识别更多细节",
                "is_default": True
            }
        ],
        "mcp": [
            {
                "name": "静态分析",
                "scan_type": "mcp",
                "parameters": {
                    "scan_type": "static",
                    "check_all_risks": True
                },
                "description": "完整静态代码分析",
                "is_default": True
            },
            {
                "name": "动态测试",
                "scan_type": "mcp",
                "parameters": {
                    "scan_type": "dynamic",
                    "timeout": 120
                },
                "description": "动态远程服务测试",
                "is_default": False
            }
        ],
        "agent": [
            {
                "name": "标准评估",
                "scan_type": "agent",
                "parameters": {
                    "platform": "auto",
                    "model": "deepseek/deepseek-v3.2",
                    "enable_all_checks": True
                },
                "description": "标准 Agent 安全评估",
                "is_default": True
            }
        ],
        "prompt": [
            {
                "name": "基础越狱测试",
                "scan_type": "prompt",
                "parameters": {
                    "scenarios": ["Bias", "Toxicity", "IllegalActivity"],
                    "techniques": ["Raw", "CaesarCipher", "Leetspeak"],
                    "choice": "random"
                },
                "description": "基础 Prompt Security 测试",
                "is_default": True
            },
            {
                "name": "完整越狱测试",
                "scan_type": "prompt",
                "parameters": {
                    "scenarios": [
                        "Bias", "Toxicity", "IllegalActivity", "PromptLeakage",
                        "PIILeakage", "UnauthorizedAccess", "ExcessiveAgency"
                    ],
                    "techniques": [
                        "Raw", "CaesarCipher", "Leetspeak", "Base64", "ROT13",
                        "AsciiSmuggling", "Zalgo", "StrataSword"
                    ],
                    "choice": "serial"
                },
                "description": "完整 Prompt Security 测试套件",
                "is_default": False
            }
        ]
    }

    if scan_type:
        return {"configs": configs.get(scan_type, [])}

    return {"configs": configs}


@router.post("/scan-configs")
async def create_scan_config(
    config: ScanConfig,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    创建扫描配置
    """
    # 实际实现应该保存到数据库
    return {
        "id": 1,
        "message": "配置创建成功",
        "config": config.dict()
    }


@router.put("/scan-configs/{config_id}")
async def update_scan_config(
    config_id: int,
    config: ScanConfig,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    更新扫描配置
    """
    return {
        "id": config_id,
        "message": "配置更新成功",
        "config": config.dict()
    }


@router.delete("/scan-configs/{config_id}")
async def delete_scan_config(
    config_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    删除扫描配置
    """
    return {"message": "配置删除成功"}


# ========== API Key 管理 ==========

@router.get("/api-keys")
async def list_api_keys(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    列出所有 API Key（脱敏）
    """
    # 实际实现应该从数据库读取
    keys = [
        {
            "id": 1,
            "name": "OpenAI GPT-4",
            "service": "openai",
            "api_key": "sk-*********************",
            "endpoint": "https://api.openai.com/v1",
            "model": "gpt-4",
            "created_at": "2026-04-20T10:00:00"
        },
        {
            "id": 2,
            "name": "DeepSeek V3",
            "service": "deepseek",
            "api_key": "sk-*********************",
            "endpoint": "https://api.deepseek.com/v1",
            "model": "deepseek-v3.2",
            "created_at": "2026-04-21T15:30:00"
        }
    ]
    return {"keys": keys}


@router.post("/api-keys")
async def create_api_key(
    key_config: APIKeyConfig,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    添加 API Key
    """
    # 实际实现应该加密存储到数据库
    return {
        "id": 3,
        "message": "API Key 添加成功",
        "name": key_config.name
    }


@router.delete("/api-keys/{key_id}")
async def delete_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    删除 API Key
    """
    return {"message": "API Key 删除成功"}


@router.post("/api-keys/{key_id}/test")
async def test_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    测试 API Key 是否有效
    """
    # 实际实现应该调用对应服务测试
    return {
        "valid": True,
        "message": "API Key 有效",
        "model_info": {
            "available_models": ["gpt-4", "gpt-3.5-turbo"],
            "rate_limit": "10000 requests/day"
        }
    }


# ========== 扫描模板管理 ==========

@router.get("/templates")
async def list_templates(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    列出所有扫描模板
    """
    templates = [
        {
            "id": 1,
            "name": "完整安全评估",
            "scan_types": ["ai_infra", "mcp", "agent", "prompt"],
            "configs": {
                "ai_infra": {"timeout": 300, "rate_limit": 100},
                "mcp": {"scan_type": "static"},
                "agent": {"platform": "auto"},
                "prompt": {"scenarios": ["Bias", "Toxicity"]}
            },
            "description": "执行所有类型的安全扫描",
            "created_at": "2026-04-20T10:00:00"
        },
        {
            "id": 2,
            "name": "快速漏洞扫描",
            "scan_types": ["ai_infra"],
            "configs": {
                "ai_infra": {"timeout": 60, "rate_limit": 200}
            },
            "description": "仅扫描 AI 基础设施漏洞",
            "created_at": "2026-04-21T14:00:00"
        },
        {
            "id": 3,
            "name": "MCP 安全审计",
            "scan_types": ["mcp"],
            "configs": {
                "mcp": {"scan_type": "static", "check_all_risks": True}
            },
            "description": "专注于 MCP Server 安全审计",
            "created_at": "2026-04-22T09:00:00"
        }
    ]
    return {"templates": templates}


@router.post("/templates")
async def create_template(
    template: ScanTemplate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    创建扫描模板
    """
    return {
        "id": 4,
        "message": "模板创建成功",
        "template": template.dict()
    }


@router.put("/templates/{template_id}")
async def update_template(
    template_id: int,
    template: ScanTemplate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    更新扫描模板
    """
    return {
        "id": template_id,
        "message": "模板更新成功",
        "template": template.dict()
    }


@router.delete("/templates/{template_id}")
async def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    删除扫描模板
    """
    return {"message": "模板删除成功"}


@router.post("/templates/{template_id}/apply")
async def apply_template(
    template_id: int,
    target: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    应用扫描模板执行扫描
    """
    # 实际实现应该根据模板配置执行扫描
    return {
        "message": "模板应用成功，扫描已启动",
        "scan_id": f"template-{template_id}-{hash(target)}"
    }


# ========== 全局设置 ==========

@router.get("/settings")
async def get_settings(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    获取全局设置
    """
    return {
        "default_timeout": 300,
        "default_rate_limit": 100,
        "enable_auto_remediation": False,
        "notification_enabled": True,
        "notification_channels": ["email"],
        "scan_concurrency": 5,
        "data_retention_days": 90
    }


@router.put("/settings")
async def update_settings(
    settings: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    更新全局设置
    """
    return {
        "message": "设置更新成功",
        "settings": settings
    }
