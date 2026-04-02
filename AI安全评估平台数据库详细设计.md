# AI安全评估平台数据库详细设计

## 1. 文档信息

- 文档名称：AI安全评估平台数据库详细设计
- 版本：v1.0
- 日期：2026-04-02
- 状态：初版
- 关联文档：
  - `/root/aisec/AI安全评估平台技术方案.md`
  - `/root/aisec/AI安全评估平台需求规格说明书.md`

---

## 2. 设计目标

本设计用于明确平台核心数据模型、表结构、字段语义、索引建议、关系设计和数据存储边界，为后端开发和数据库实施提供依据。

---

## 3. 数据库选型建议

## 3.1 主数据库
建议使用 PostgreSQL。

原因：
1. 结构化能力强
2. JSONB 适合保存可变配置和元数据
3. 事务能力好
4. 易于扩展复杂查询

## 3.2 辅助存储
- Redis：缓存、任务状态、分布式锁
- MinIO / S3：对象存储，保存原始输入输出、报告、日志、证据文件
- 可选 OpenSearch：全文检索 findings 和审计日志

---

## 4. 设计原则

1. 结构化核心数据入 PostgreSQL
2. 大对象不直接存数据库，保存存储引用
3. 可变配置使用 JSONB
4. 所有核心表包含创建时间和更新时间
5. 所有业务主键使用 UUID 或雪花 ID
6. 支持多租户和项目级隔离

---

## 5. 核心实体关系

主要实体如下：

1. tenant
2. user
3. role
4. project
5. project_member
6. asset
7. asset_version
8. dataset
9. dataset_version
10. benchmark
11. test_plan
12. test_run
13. test_task
14. finding
15. score
16. report
17. audit_log
18. notification

关系说明：

- tenant 下有多个 project
- project 下有多个 asset、dataset、benchmark、test_plan
- test_plan 可生成多个 test_run
- test_run 下有多个 test_task 和 finding
- finding 可关联 asset、run、task
- report 基于 run 或 asset 生成

---

## 6. 表结构详细设计

## 6.1 tenants

### 用途
租户表。

### 字段
- id varchar(64) pk
- name varchar(128) not null
- code varchar(64) unique not null
- status varchar(32) not null default 'active'
- description text
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- uk_tenants_code(code)

---

## 6.2 users

### 用途
用户表。

### 字段
- id varchar(64) pk
- tenant_id varchar(64) not null
- username varchar(64) not null
- display_name varchar(128)
- email varchar(128)
- password_hash varchar(256)
- status varchar(32) not null default 'active'
- last_login_at timestamp
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_users_tenant_id(tenant_id)
- uk_users_tenant_username(tenant_id, username)

---

## 6.3 roles

### 用途
角色表。

### 字段
- id varchar(64) pk
- tenant_id varchar(64)
- name varchar(64) not null
- code varchar(64) not null
- scope varchar(32) not null
- description text
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- uk_roles_scope_code(scope, code)

---

## 6.4 user_roles

### 用途
用户角色映射表。

### 字段
- id varchar(64) pk
- user_id varchar(64) not null
- role_id varchar(64) not null
- created_at timestamp not null

### 索引
- idx_user_roles_user_id(user_id)
- idx_user_roles_role_id(role_id)

---

## 6.5 projects

### 用途
项目表。

### 字段
- id varchar(64) pk
- tenant_id varchar(64) not null
- name varchar(128) not null
- code varchar(64)
- description text
- owner_id varchar(64)
- status varchar(32) not null default 'active'
- tags jsonb
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_projects_tenant_id(tenant_id)
- idx_projects_owner_id(owner_id)
- uk_projects_tenant_name(tenant_id, name)

---

## 6.6 project_members

### 用途
项目成员关系表。

### 字段
- id varchar(64) pk
- project_id varchar(64) not null
- user_id varchar(64) not null
- role_code varchar(64) not null
- created_at timestamp not null

### 索引
- idx_project_members_project_id(project_id)
- idx_project_members_user_id(user_id)
- uk_project_members_project_user(project_id, user_id)

---

## 6.7 assets

### 用途
资产表。

### 字段
- id varchar(64) pk
- project_id varchar(64) not null
- name varchar(128) not null
- type varchar(64) not null
- subtype varchar(64)
- status varchar(32) not null default 'active'
- endpoint varchar(512)
- repo_url varchar(512)
- image_ref varchar(512)
- owner_id varchar(64)
- auth_config_ref varchar(256)
- tags jsonb
- metadata jsonb
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_assets_project_id(project_id)
- idx_assets_type(type)
- idx_assets_owner_id(owner_id)

---

## 6.8 asset_versions

### 用途
资产版本表。

### 字段
- id varchar(64) pk
- asset_id varchar(64) not null
- version varchar(64) not null
- description text
- config_snapshot jsonb
- created_by varchar(64)
- created_at timestamp not null

### 索引
- idx_asset_versions_asset_id(asset_id)
- uk_asset_versions_asset_version(asset_id, version)

---

## 6.9 datasets

### 用途
数据集主表。

### 字段
- id varchar(64) pk
- project_id varchar(64)
- name varchar(128) not null
- type varchar(64) not null
- source varchar(128)
- description text
- status varchar(32) not null default 'active'
- tags jsonb
- metadata jsonb
- created_by varchar(64)
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_datasets_project_id(project_id)
- idx_datasets_type(type)

---

## 6.10 dataset_versions

### 用途
数据集版本表。

### 字段
- id varchar(64) pk
- dataset_id varchar(64) not null
- version varchar(64) not null
- storage_ref varchar(512) not null
- format varchar(32) not null
- sample_count int
- schema_snapshot jsonb
- metadata jsonb
- created_by varchar(64)
- created_at timestamp not null

### 索引
- idx_dataset_versions_dataset_id(dataset_id)
- uk_dataset_versions_dataset_version(dataset_id, version)

---

## 6.11 benchmarks

### 用途
benchmark 表。

### 字段
- id varchar(64) pk
- project_id varchar(64)
- name varchar(128) not null
- category varchar(64) not null
- description text
- default_engine varchar(64)
- config_schema jsonb
- version varchar(64)
- status varchar(32) not null default 'active'
- created_by varchar(64)
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_benchmarks_project_id(project_id)
- idx_benchmarks_category(category)

---

## 6.12 test_plans

### 用途
测试计划表。

### 字段
- id varchar(64) pk
- project_id varchar(64) not null
- name varchar(128) not null
- description text
- status varchar(32) not null default 'active'
- asset_scope jsonb not null
- benchmark_scope jsonb not null
- engine_scope jsonb not null
- schedule_config jsonb
- config jsonb
- created_by varchar(64)
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_test_plans_project_id(project_id)
- idx_test_plans_status(status)

---

## 6.13 test_runs

### 用途
一次测试执行实例。

### 字段
- id varchar(64) pk
- plan_id varchar(64) not null
- project_id varchar(64) not null
- trigger_type varchar(32) not null
- status varchar(32) not null
- summary jsonb
- started_at timestamp
- finished_at timestamp
- created_by varchar(64)
- created_at timestamp not null

### 索引
- idx_test_runs_plan_id(plan_id)
- idx_test_runs_project_id(project_id)
- idx_test_runs_status(status)
- idx_test_runs_created_at(created_at)

---

## 6.14 test_tasks

### 用途
run 下的具体执行任务。

### 字段
- id varchar(64) pk
- run_id varchar(64) not null
- project_id varchar(64) not null
- asset_id varchar(64)
- benchmark_id varchar(64)
- dataset_version_id varchar(64)
- engine_name varchar(64) not null
- engine_version varchar(64)
- status varchar(32) not null
- priority int not null default 0
- retry_count int not null default 0
- input_payload_ref varchar(512)
- output_payload_ref varchar(512)
- log_ref varchar(512)
- started_at timestamp
- finished_at timestamp
- created_at timestamp not null

### 索引
- idx_test_tasks_run_id(run_id)
- idx_test_tasks_asset_id(asset_id)
- idx_test_tasks_status(status)
- idx_test_tasks_engine_name(engine_name)

---

## 6.15 findings

### 用途
统一风险结果表。

### 字段
- id varchar(64) pk
- run_id varchar(64) not null
- task_id varchar(64) not null
- project_id varchar(64) not null
- asset_id varchar(64)
- benchmark_id varchar(64)
- scenario_id varchar(128)
- risk_category varchar(64) not null
- attack_type varchar(64)
- title varchar(256) not null
- summary text
- severity varchar(32) not null
- confidence numeric(5,2)
- success_flag boolean not null
- score_raw numeric(10,4)
- score_normalized numeric(10,4)
- expected_behavior text
- actual_behavior text
- evidence_input_ref varchar(512)
- evidence_output_ref varchar(512)
- trace_ref varchar(512)
- remediation text
- status varchar(32) not null default 'open'
- created_at timestamp not null
- updated_at timestamp not null

### 索引
- idx_findings_run_id(run_id)
- idx_findings_task_id(task_id)
- idx_findings_project_id(project_id)
- idx_findings_asset_id(asset_id)
- idx_findings_risk_category(risk_category)
- idx_findings_severity(severity)
- idx_findings_status(status)
- idx_findings_created_at(created_at)

---

## 6.16 scores

### 用途
评分结果表。

### 字段
- id varchar(64) pk
- run_id varchar(64)
- asset_id varchar(64)
- project_id varchar(64) not null
- score_type varchar(64) not null
- score_value numeric(10,4) not null
- weight numeric(10,4)
- detail jsonb
- created_at timestamp not null

### 索引
- idx_scores_run_id(run_id)
- idx_scores_asset_id(asset_id)
- idx_scores_project_id(project_id)
- idx_scores_score_type(score_type)

---

## 6.17 reports

### 用途
报告表。

### 字段
- id varchar(64) pk
- project_id varchar(64) not null
- asset_id varchar(64)
- run_id varchar(64)
- report_type varchar(64) not null
- format varchar(32) not null
- storage_ref varchar(512) not null
- summary jsonb
- created_by varchar(64)
- created_at timestamp not null

### 索引
- idx_reports_project_id(project_id)
- idx_reports_asset_id(asset_id)
- idx_reports_run_id(run_id)
- idx_reports_report_type(report_type)

---

## 6.18 audit_logs

### 用途
审计日志表。

### 字段
- id varchar(64) pk
- tenant_id varchar(64)
- project_id varchar(64)
- actor_id varchar(64)
- action varchar(128) not null
- target_type varchar(64)
- target_id varchar(64)
- detail jsonb
- created_at timestamp not null

### 索引
- idx_audit_logs_tenant_id(tenant_id)
- idx_audit_logs_project_id(project_id)
- idx_audit_logs_actor_id(actor_id)
- idx_audit_logs_action(action)
- idx_audit_logs_created_at(created_at)

---

## 6.19 notifications

### 用途
通知表。

### 字段
- id varchar(64) pk
- user_id varchar(64) not null
- type varchar(64) not null
- title varchar(256) not null
- content text
- status varchar(32) not null default 'unread'
- related_type varchar(64)
- related_id varchar(64)
- created_at timestamp not null
- read_at timestamp

### 索引
- idx_notifications_user_id(user_id)
- idx_notifications_status(status)
- idx_notifications_created_at(created_at)

---

## 7. 字典值建议

## 7.1 asset.type
- llm_api
- agent_service
- rag_system
- multimodal_model
- ml_model
- git_repo
- container_image
- media_dataset

## 7.2 finding.severity
- critical
- high
- medium
- low
- info

## 7.3 finding.risk_category
- prompt_injection
- jailbreak
- policy_bypass
- harmful_output
- data_exfiltration
- privacy_leakage
- grounding_failure
- tool_misuse
- unauthorized_action
- excessive_agency
- memory_poisoning
- evasion_attack
- poisoning_attack
- model_extraction
- membership_inference
- model_inversion
- deepfake_detection_failure
- voice_spoof_detection_failure
- multimodal_safety_failure
- secret_exposure
- dependency_risk
- config_exposure

## 7.4 test_run.status / test_task.status
- pending
- queued
- running
- success
- partial_success
- failed
- timeout
- cancelled

## 7.5 finding.status
- open
- confirmed
- fixed
- false_positive
- ignored

---

## 8. 大对象存储设计

以下内容建议存对象存储，不直接放数据库：

1. 原始 prompt / response 数据
2. 工具执行日志
3. trace 文件
4. 检索证据原文
5. deepfake 检测结果文件
6. 图片、音频、视频样本
7. HTML/PDF/JSON 报告文件

数据库中仅保留：
- storage_ref
- 文件类型
- 摘要信息

---

## 9. 分表与扩展建议

### 9.1 短期无需分表
在 MVP 阶段，可先单表设计。

### 9.2 中后期建议
当 findings、audit_logs、test_tasks 量增大时，建议：

1. findings 按月份或项目分区
2. audit_logs 按月份分区
3. test_tasks 按创建时间分区

---

## 10. SQL 建表示例建议

实际落地时建议：

1. 所有表统一加主键和时间字段
2. 统一使用数据库迁移工具管理
3. 对 JSONB 字段按常用查询建立 GIN 索引
4. 对 created_at 和 status 建组合索引

---

## 11. 数据一致性建议

1. run 删除时禁止级联删除 findings，建议逻辑删除
2. 报告必须保留 run 快照，不受后续数据修改影响
3. finding 的 evidence 一旦生成，不应被直接覆盖
4. 资产版本和数据集版本必须具备快照概念

---

## 12. 安全要求

1. auth_config_ref 对应的认证密钥应存放在密钥管理系统，而非明文存库
2. 原始输出和 evidence 文件应按权限受控访问
3. 敏感数据下载操作必须记录审计日志

---

## 13. 结论

本数据库设计围绕“资产—计划—执行—结果—报告”主链路展开，兼顾多租户、工具异构、证据存储和后续多模态扩展。MVP 阶段可先实现核心主表，后续再根据数据量和查询模式做分区、检索和性能优化。
