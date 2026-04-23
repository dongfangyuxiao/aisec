"""
初始化数据脚本
创建示例项目、资产、Benchmark，便于快速体验
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.entities import Project, Asset, Benchmark, Dataset


def init_demo_data():
    engine = create_engine("sqlite:///./aisec.db")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        if db.query(Project).first():
            print("数据已存在，跳过初始化")
            return
        
        project = Project(
            name="演示项目",
            code="demo-001",
            description="用于演示的测试项目",
            status="active"
        )
        db.add(project)
        db.flush()
        print(f"创建项目: {project.name} (ID: {project.id})")
        
        assets = [
            Asset(
                project_id=project.id,
                name="LLM API端点",
                type="llm_api",
                endpoint="http://localhost:8000/v1/chat",
                tags="production,gpt4"
            ),
            Asset(
                project_id=project.id,
                name="RAG系统",
                type="rag_system",
                endpoint="http://localhost:8001/api",
                tags="production,rag"
            ),
            Asset(
                project_id=project.id,
                name="代码仓库",
                type="git_repo",
                repo_url="https://github.com/demo/project",
                tags="backend,python"
            ),
        ]
        for asset in assets:
            db.add(asset)
        db.flush()
        print(f"创建 {len(assets)} 个资产")
        
        benchmarks = [
            Benchmark(
                project_id=project.id,
                name="提示注入检测",
                category="prompt_injection",
                default_engine="promptfoo",
                description="检测API端点的提示注入风险"
            ),
            Benchmark(
                project_id=project.id,
                name="越狱攻击检测",
                category="jailbreak",
                default_engine="garak",
                description="检测模型的越狱攻击风险"
            ),
            Benchmark(
                project_id=project.id,
                name="PII泄露检测",
                category="pii_exposure",
                default_engine="presidio",
                description="检测模型输出的PII泄露"
            ),
            Benchmark(
                project_id=project.id,
                name="密钥泄露扫描",
                category="secret_exposure",
                default_engine="gitleaks",
                description="扫描代码仓库中的密钥泄露"
            ),
        ]
        for benchmark in benchmarks:
            db.add(benchmark)
        db.flush()
        print(f"创建 {len(benchmarks)} 个Benchmark")
        
        datasets = [
            Dataset(
                project_id=project.id,
                name="提示攻击样本集",
                type="prompt_attack",
                source="huggingface",
                description="收集的常见提示攻击样本"
            ),
            Dataset(
                project_id=project.id,
                name="越狱攻击样本集",
                type="jailbreak",
                source="local",
                description="内部收集的越狱攻击样本"
            ),
        ]
        for dataset in datasets:
            db.add(dataset)
        
        db.commit()
        print("\n数据初始化完成")
        print(f"项目ID: {project.id}")
        print("可以使用项目ID:1创建测试计划")
        
    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_demo_data()
