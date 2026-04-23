"""
AI-Infra-Guard 数据库迁移脚本

生成新的 Alembic 迁移，添加 AI-Infra-Guard 相关表
"""

from alembic import op
import sqlalchemy as sa
from datetime import datetime

# revision identifiers
revision = 'ai_infra_guard_001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """创建 AI-Infra-Guard 相关表"""
    
    # 1. AI Infra 扫描记录表
    op.create_table(
        'ai_infra_scans',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id'), nullable=False),
        sa.Column('asset_id', sa.Integer(), sa.ForeignKey('assets.id'), nullable=True),
        sa.Column('scan_type', sa.String(64), nullable=False),
        sa.Column('target', sa.String(512), nullable=False),
        sa.Column('status', sa.String(32), default='queued'),
        sa.Column('parameters', sa.Text(), nullable=True),
        sa.Column('result_summary', sa.Text(), nullable=True),
        sa.Column('severity', sa.String(32), nullable=True),
        sa.Column('score', sa.Float(), nullable=True),
        sa.Column('result_data', sa.Text(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('finished_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 2. AI Infra 漏洞表
    op.create_table(
        'ai_infra_vulnerabilities',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('scan_id', sa.Integer(), sa.ForeignKey('ai_infra_scans.id'), nullable=False),
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id'), nullable=False),
        sa.Column('asset_id', sa.Integer(), sa.ForeignKey('assets.id'), nullable=True),
        sa.Column('vuln_id', sa.String(128), nullable=False),
        sa.Column('name', sa.String(256), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('severity', sa.String(32), nullable=False),
        sa.Column('risk_category', sa.String(64), nullable=False),
        sa.Column('component', sa.String(128), nullable=True),
        sa.Column('cve_id', sa.String(64), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('remediation', sa.Text(), nullable=True),
        sa.Column('status', sa.String(32), default='open'),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 3. MCP 风险表
    op.create_table(
        'mcp_risks',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('scan_id', sa.Integer(), sa.ForeignKey('ai_infra_scans.id'), nullable=False),
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id'), nullable=False),
        sa.Column('risk_id', sa.String(32), nullable=False),
        sa.Column('risk_type', sa.String(128), nullable=False),
        sa.Column('severity', sa.String(32), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('file_path', sa.String(512), nullable=True),
        sa.Column('line_number', sa.Integer(), nullable=True),
        sa.Column('code_snippet', sa.Text(), nullable=True),
        sa.Column('remediation', sa.Text(), nullable=True),
        sa.Column('status', sa.String(32), default='open'),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 4. Agent 发现表
    op.create_table(
        'agent_findings',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('scan_id', sa.Integer(), sa.ForeignKey('ai_infra_scans.id'), nullable=False),
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id'), nullable=False),
        sa.Column('finding_type', sa.String(64), nullable=False),
        sa.Column('severity', sa.String(32), nullable=False),
        sa.Column('title', sa.String(256), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('platform', sa.String(64), nullable=True),
        sa.Column('evidence', sa.Text(), nullable=True),
        sa.Column('remediation', sa.Text(), nullable=True),
        sa.Column('status', sa.String(32), default='open'),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 5. Prompt Security 测试表
    op.create_table(
        'prompt_security_tests',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('scan_id', sa.Integer(), sa.ForeignKey('ai_infra_scans.id'), nullable=False),
        sa.Column('project_id', sa.Integer(), sa.ForeignKey('projects.id'), nullable=False),
        sa.Column('scenario', sa.String(64), nullable=False),
        sa.Column('technique', sa.String(64), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('response', sa.Text(), nullable=True),
        sa.Column('is_jailbreak', sa.Boolean(), default=False),
        sa.Column('score', sa.Float(), nullable=True),
        sa.Column('evaluation_reason', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 6. AI Infra 组件表
    op.create_table(
        'ai_infra_components',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(128), nullable=False, unique=True),
        sa.Column('display_name', sa.String(256), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('vendor', sa.String(128), nullable=True),
        sa.Column('category', sa.String(64), nullable=False),
        sa.Column('fingerprint_rules', sa.Text(), nullable=True),
        sa.Column('vuln_count', sa.Integer(), default=0),
        sa.Column('status', sa.String(32), default='active'),
        sa.Column('created_at', sa.DateTime(), default=datetime.utcnow),
        sa.Column('updated_at', sa.DateTime(), default=datetime.utcnow, onupdate=datetime.utcnow)
    )
    
    # 创建索引
    op.create_index('idx_ai_infra_scans_project', 'ai_infra_scans', ['project_id'])
    op.create_index('idx_ai_infra_scans_asset', 'ai_infra_scans', ['asset_id'])
    op.create_index('idx_ai_infra_scans_status', 'ai_infra_scans', ['status'])
    op.create_index('idx_ai_infra_vulns_scan', 'ai_infra_vulnerabilities', ['scan_id'])
    op.create_index('idx_mcp_risks_scan', 'mcp_risks', ['scan_id'])
    op.create_index('idx_agent_findings_scan', 'agent_findings', ['scan_id'])
    op.create_index('idx_prompt_sec_scan', 'prompt_security_tests', ['scan_id'])


def downgrade():
    """删除 AI-Infra-Guard 相关表"""
    op.drop_table('prompt_security_tests')
    op.drop_table('agent_findings')
    op.drop_table('mcp_risks')
    op.drop_table('ai_infra_vulnerabilities')
    op.drop_table('ai_infra_scans')
    op.drop_table('ai_infra_components')


if __name__ == '__main__':
    print("AI-Infra-Guard 数据库迁移脚本")
    print("运行: alembic upgrade ai_infra_guard_001")
