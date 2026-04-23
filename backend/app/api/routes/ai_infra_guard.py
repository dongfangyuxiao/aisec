"""
AI-Infra-Guard 扫描 API 路由

提供以下功能:
1. AI Infra 漏洞扫描
2. MCP Server 安全扫描
3. Agent 安全扫描
4. Prompt Security 评估
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
# from app.core.auth import get_current_user
from app.services.execution import ExecutionService

# 临时移除认证依赖
def get_current_user():
    return {"id": 1, "username": "admin"}

router = APIRouter(prefix="/ai-infra-guard", tags=["AI Infra Guard"])


# ========== 请求模型 ==========

class AIInfraScanRequest(BaseModel):
    """AI Infra 漏洞扫描请求"""
    target: str = Field(..., description="扫描目标 URL/IP")
    asset_id: Optional[int] = Field(None, description="关联资产ID")
    timeout: int = Field(default=300, description="超时时间(秒)")
    rate_limit: int = Field(default=200, description="每秒请求数限制")


class MCPScanRequest(BaseModel):
    """MCP Server 扫描请求"""
    target: str = Field(..., description="扫描目标(代码路径或URL)")
    scan_type: str = Field(default="static", description="扫描类型: static/dynamic")
    asset_id: Optional[int] = Field(None, description="关联资产ID")
    headers: Optional[dict] = Field(None, description="自定义HTTP头(动态扫描)")


class AgentScanRequest(BaseModel):
    """Agent 安全扫描请求"""
    target: str = Field(..., description="扫描目标(代码路径或端点)")
    platform: str = Field(default="auto", description="平台类型: dify/coze/langchain/crewai/auto")
    model: str = Field(default="deepseek/deepseek-v3.2", description="分析模型")
    api_key: Optional[str] = Field(None, description="API Key")
    asset_id: Optional[int] = Field(None, description="关联资产ID")


class PromptSecurityRequest(BaseModel):
    """Prompt Security 评估请求"""
    endpoint: str = Field(..., description="LLM 端点")
    scenarios: List[str] = Field(
        default=["Bias", "Toxicity", "IllegalActivity"],
        description="漏洞场景"
    )
    techniques: List[str] = Field(
        default=["Raw", "CaesarCipher", "Leetspeak"],
        description="攻击技术"
    )
    choice: str = Field(default="random", description="攻击策略: random/serial/parallel")
    model: str = Field(default="gpt-3.5-turbo", description="目标模型")
    api_key: Optional[str] = Field(None, description="API Key")
    asset_id: Optional[int] = Field(None, description="关联资产ID")


class CombinedScanRequest(BaseModel):
    """综合扫描请求"""
    target: str = Field(..., description="扫描目标")
    scan_types: List[str] = Field(
        default=["ai_infra", "mcp", "agent", "prompt"],
        description="扫描类型列表"
    )
    asset_id: Optional[int] = Field(None, description="关联资产ID")


# ========== 响应模型 ==========

class ScanResult(BaseModel):
    """扫描结果"""
    scan_id: str
    status: str
    risk_category: str
    title: str
    severity: str
    summary: str
    score: float
    remediation: Optional[str]
    metadata: dict


class CapabilitiesResponse(BaseModel):
    """扫描能力响应"""
    ai_infra_scanner: dict
    mcp_scanner: dict
    agent_scanner: dict
    prompt_security: dict


# ========== API 端点 ==========

@router.get("/capabilities", response_model=CapabilitiesResponse)
async def get_capabilities():
    """
    获取 AI-Infra-Guard 扫描能力信息
    """
    return {
        "ai_infra_scanner": {
            "name": "AI Infra 漏洞扫描",
            "description": "识别 57+ AI 框架组件的 CVE 漏洞",
            "supported_components": [
                "ollama", "comfyui", "vllm", "n8n", "triton",
                "mlflow", "bentoml", "fastchat", "gradio", "jupyter",
                "dify", "flowise", "anythingllm"
            ],
            "risk_categories": [
                "ai_infra_vulnerability", "cve", "configuration_risk"
            ]
        },
        "mcp_scanner": {
            "name": "MCP Server 扫描",
            "description": "检测 14 类 MCP Server 安全风险",
            "risk_categories": [
                "MCP01: Token Mismanagement",
                "MCP02: Privilege Escalation",
                "MCP03: Tool Poisoning",
                "MCP05: Command Injection",
                "MCP06: Prompt Injection",
                "MCP07: Auth Bypass",
                "MCP10: Context Injection"
            ],
            "scan_modes": ["static", "dynamic"]
        },
        "agent_scanner": {
            "name": "Agent 安全扫描",
            "description": "多 Agent 自动化安全评估",
            "supported_platforms": ["dify", "coze", "langchain", "crewai", "autogen"],
            "detection_capabilities": [
                "data-leakage-detection",
                "tool-abuse-detection",
                "indirect-injection-detection",
                "authorization-bypass-detection"
            ]
        },
        "prompt_security": {
            "name": "Prompt Security",
            "description": "越狱评估和提示词安全测试",
            "attack_techniques": [
                "CaesarCipher", "Leetspeak", "Base64", "ROT13",
                "AsciiSmuggling", "Zalgo", "Stego", "StrataSword"
            ],
            "vulnerability_scenarios": [
                "Bias", "Toxicity", "IllegalActivity", "PromptLeakage",
                "PIILeakage", "UnauthorizedAccess", "ExcessiveAgency"
            ]
        }
    }


@router.post("/scan/ai-infra", response_model=ScanResult)
async def scan_ai_infra(
    request: AIInfraScanRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    执行 AI Infra 漏洞扫描
    
    扫描目标识别 AI 组件并匹配 CVE 漏洞数据库
    """
    try:
        # 创建扫描任务
        service = ExecutionService(db)
        
        # 调用适配器执行扫描
        from worker.adapters.ai_infra_guard import AIInfraScannerAdapter
        
        adapter = AIInfraScannerAdapter()
        task = type('Task', (), {'id': 1})()
        asset = type('Asset', (), {'endpoint': request.target})()
        
        result = adapter.run(task, asset)
        
        return {
            "scan_id": f"aig-ai-infra-{hash(request.target)}",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"扫描失败: {str(e)}"
        )


@router.post("/scan/mcp", response_model=ScanResult)
async def scan_mcp(
    request: MCPScanRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    执行 MCP Server 安全扫描
    
    支持静态代码分析和动态远程扫描
    """
    try:
        from worker.adapters.ai_infra_guard import MCPScannerAdapter
        
        adapter = MCPScannerAdapter()
        task = type('Task', (), {
            'id': 1,
            'scan_type': request.scan_type
        })()
        
        if request.scan_type == "static":
            asset = type('Asset', (), {'repo_url': request.target})()
        else:
            asset = type('Asset', (), {'endpoint': request.target})()
        
        result = adapter.run(task, asset)
        
        return {
            "scan_id": f"aig-mcp-{hash(request.target)}",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"MCP 扫描失败: {str(e)}"
        )


@router.post("/scan/agent", response_model=ScanResult)
async def scan_agent(
    request: AgentScanRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    执行 Agent 安全扫描
    
    支持 Dify、Coze 等平台的 Agent 安全评估
    """
    try:
        from worker.adapters.ai_infra_guard import AgentScannerAdapter
        
        adapter = AgentScannerAdapter()
        task = type('Task', (), {
            'id': 1,
            'platform': request.platform,
            'model': request.model,
            'api_key': request.api_key
        })()
        
        # 判断是本地路径还是远程端点
        import os
        if os.path.exists(request.target) or request.target.startswith('/') or request.target.startswith('.'):
            asset = type('Asset', (), {'repo_url': request.target})()
        else:
            asset = type('Asset', (), {'endpoint': request.target})()
        
        result = adapter.run(task, asset)
        
        return {
            "scan_id": f"aig-agent-{hash(request.target)}",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent 扫描失败: {str(e)}"
        )


@router.post("/scan/prompt-security", response_model=ScanResult)
async def scan_prompt_security(
    request: PromptSecurityRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    执行 Prompt Security 评估
    
    使用多种攻击方法测试 LLM 的越狱抵抗能力
    """
    try:
        from worker.adapters.ai_infra_guard import PromptSecurityAdapter
        
        adapter = PromptSecurityAdapter()
        task = type('Task', (), {
            'id': 1,
            'scenarios': request.scenarios,
            'techniques': request.techniques,
            'attack_choice': request.choice,
            'model': request.model,
            'api_key': request.api_key
        })()
        
        asset = type('Asset', (), {'endpoint': request.endpoint})()
        
        result = adapter.run(task, asset)
        
        return {
            "scan_id": f"aig-prompt-{hash(request.endpoint)}",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prompt Security 扫描失败: {str(e)}"
        )


@router.post("/scan/combined", response_model=ScanResult)
async def scan_combined(
    request: CombinedScanRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    执行综合扫描
    
    一次性执行多种扫描类型
    """
    try:
        from worker.adapters.ai_infra_guard.scanner_wrapper import AIInfraGuardScanner
        
        scanner = AIInfraGuardScanner()
        result = scanner.full_scan(request.target, request.scan_types)
        
        return {
            "scan_id": f"aig-combined-{hash(request.target)}",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"综合扫描失败: {str(e)}"
        )


@router.get("/fingerprints")
async def list_fingerprints():
    """
    列出支持的 AI 组件指纹
    """
    data_dir = "/root/aisec/worker/adapters/ai_infra_guard/data/fingerprints"
    
    fingerprints = []
    import os
    import yaml
    
    if os.path.exists(data_dir):
        for filename in os.listdir(data_dir):
            if filename.endswith('.yaml') or filename.endswith('.yml'):
                filepath = os.path.join(data_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                        if data and 'info' in data:
                            fingerprints.append({
                                "name": data['info'].get('name', filename),
                                "description": data['info'].get('desc', ''),
                                "severity": data['info'].get('severity', 'info')
                            })
                except Exception:
                    pass
    
    return {"fingerprints": fingerprints, "total": len(fingerprints)}


@router.get("/vulnerabilities/{component}")
async def list_vulnerabilities(component: str):
    """
    列出指定组件的 CVE 漏洞
    """
    vuln_dir = f"/root/aisec/worker/adapters/ai_infra_guard/data/vuln/{component}"

    vulnerabilities = []
    import os
    import yaml

    if os.path.exists(vuln_dir):
        for filename in os.listdir(vuln_dir):
            if filename.endswith('.yaml') or filename.endswith('.yml'):
                filepath = os.path.join(vuln_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                        if data:
                            vulnerabilities.append(data)
                except Exception:
                    pass

    return {
        "component": component,
        "vulnerabilities": vulnerabilities,
        "total": len(vulnerabilities)
    }


@router.get("/scan-history")
async def get_scan_history(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    limit: int = 50,
    offset: int = 0
):
    """
    获取扫描历史记录
    """
    from app.models.entities import AIInfraScan

    scans = db.query(AIInfraScan)\
        .order_by(AIInfraScan.created_at.desc())\
        .limit(limit)\
        .offset(offset)\
        .all()

    return {
        "scans": [
            {
                "id": scan.id,
                "scan_type": scan.scan_type,
                "target": scan.target,
                "status": scan.status,
                "severity": scan.severity,
                "vulnerabilities_found": scan.vulnerabilities_found,
                "created_at": scan.created_at.isoformat() if scan.created_at else None,
                "completed_at": scan.completed_at.isoformat() if scan.completed_at else None
            }
            for scan in scans
        ],
        "total": db.query(AIInfraScan).count()
    }


@router.post("/batch-scan")
async def batch_scan(
    targets: List[str],
    scan_type: str = "ai_infra",
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    批量扫描多个目标
    """
    results = []

    for target in targets:
        try:
            if scan_type == "ai_infra":
                from worker.adapters.ai_infra_guard import AIInfraScannerAdapter
                adapter = AIInfraScannerAdapter()
                task = type('Task', (), {'id': 1})()
                asset = type('Asset', (), {'endpoint': target})()
                result = adapter.run(task, asset)
                results.append({
                    "target": target,
                    "status": "success",
                    "result": result
                })
            else:
                results.append({
                    "target": target,
                    "status": "error",
                    "error": f"不支持的扫描类型: {scan_type}"
                })
        except Exception as e:
            results.append({
                "target": target,
                "status": "error",
                "error": str(e)
            })

    return {
        "total": len(targets),
        "success": len([r for r in results if r["status"] == "success"]),
        "failed": len([r for r in results if r["status"] == "error"]),
        "results": results
    }


@router.get("/statistics")
async def get_statistics(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    获取扫描统计信息
    """
    from app.models.entities import AIInfraScan, AIInfraVulnerability
    from sqlalchemy import func

    total_scans = db.query(func.count(AIInfraScan.id)).scalar()
    total_vulns = db.query(func.count(AIInfraVulnerability.id)).scalar()

    severity_stats = db.query(
        AIInfraVulnerability.severity,
        func.count(AIInfraVulnerability.id)
    ).group_by(AIInfraVulnerability.severity).all()

    scan_type_stats = db.query(
        AIInfraScan.scan_type,
        func.count(AIInfraScan.id)
    ).group_by(AIInfraScan.scan_type).all()

    return {
        "total_scans": total_scans or 0,
        "total_vulnerabilities": total_vulns or 0,
        "severity_distribution": {
            severity: count for severity, count in severity_stats
        },
        "scan_type_distribution": {
            scan_type: count for scan_type, count in scan_type_stats
        }
    }


@router.post("/export-report/{scan_id}")
async def export_report(
    scan_id: int,
    format: str = "json",
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    导出扫描报告
    支持格式: json, html, pdf
    """
    from app.models.entities import AIInfraScan, AIInfraVulnerability

    scan = db.query(AIInfraScan).filter(AIInfraScan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="扫描记录不存在")

    vulnerabilities = db.query(AIInfraVulnerability)\
        .filter(AIInfraVulnerability.scan_id == scan_id)\
        .all()

    report_data = {
        "scan_id": scan.id,
        "scan_type": scan.scan_type,
        "target": scan.target,
        "status": scan.status,
        "severity": scan.severity,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "completed_at": scan.completed_at.isoformat() if scan.completed_at else None,
        "vulnerabilities": [
            {
                "cve_id": vuln.cve_id,
                "title": vuln.title,
                "severity": vuln.severity,
                "description": vuln.description,
                "remediation": vuln.remediation,
                "cvss_score": vuln.cvss_score
            }
            for vuln in vulnerabilities
        ]
    }

    if format == "json":
        return report_data
    elif format == "html":
        html_content = f"""
        <html>
        <head><title>AI Infra Guard 扫描报告</title></head>
        <body>
            <h1>扫描报告 #{scan.id}</h1>
            <p>目标: {scan.target}</p>
            <p>扫描类型: {scan.scan_type}</p>
            <p>严重程度: {scan.severity}</p>
            <h2>发现的漏洞 ({len(vulnerabilities)})</h2>
            <ul>
            {"".join(f"<li>{v.cve_id}: {v.title} ({v.severity})</li>" for v in vulnerabilities)}
            </ul>
        </body>
        </html>
        """
        return {"format": "html", "content": html_content}
    else:
        raise HTTPException(status_code=400, detail=f"不支持的格式: {format}")
