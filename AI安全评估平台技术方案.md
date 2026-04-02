# AI安全评估平台技术方案文档

## 1. 文档信息

- 文档名称：AI安全评估平台技术方案
- 版本：v1.0
- 日期：2026-04-02
- 状态：初版
- 目标：形成一个尽可能全面的 AI 安全评估平台总体设计，支持后续产品规划、技术实现、演示汇报和迭代扩展。

---

## 2. 背景与目标

### 2.1 背景

当前 AI 系统的安全风险已经从传统模型鲁棒性问题，扩展到大模型、Agent、RAG、多模态、深度伪造、隐私泄露和应用供应链等多个层面。单一工具无法覆盖全部评估方向，实际落地通常需要将不同能力的工具组合起来，构建统一的评估平台。

结合市面上的主流工具能力，以及参考 `https://github.com/GhostWolfLab/AI_Security_Top` 中涉及的方向，本平台目标是建设一套统一的 AI 安全评估中台，对不同类型的 AI 资产进行系统化评测、风险聚合、结果分析与报告输出。

### 2.2 建设目标

本平台需要达到以下目标：

1. 支持多类 AI 资产统一接入与评估
2. 覆盖尽可能全面的 AI 安全评估方向
3. 能够接入多个开源/商用安全评估工具并统一编排
4. 将不同工具输出归一化，形成统一风险视图
5. 支持离线评测、批量任务、周期巡检、CI/CD 安全门禁
6. 输出结构化报告、风险评分、修复建议与趋势分析
7. 为后续扩展 MCP 安全、技能安全、自动化攻防等方向保留架构空间

### 2.3 非目标

当前版本不以以下内容为目标：

1. 不自行研发底层所有检测模型
2. 不在第一阶段追求所有方向的实时在线阻断
3. 不替代传统 SIEM、SOC、WAF、DLP 等完整安全产品
4. 不在初版直接覆盖所有行业合规条款映射

---

## 3. 设计原则

### 3.1 平台设计原则

1. **统一编排，不重复造轮子**
   - 优先复用成熟开源工具作为评估引擎
   - 平台价值放在统一接入、任务编排、结果治理、知识沉淀

2. **分层解耦**
   - 资产接入、任务编排、评估执行、结果归一、报告输出分层设计
   - 便于替换底层工具

3. **全面覆盖，突出重点**
   - 第一阶段优先覆盖 LLM、Agent、RAG、隐私、对抗样本和代码配置安全
   - 第二阶段扩展到多模态与深伪

4. **标准化结果模型**
   - 不同工具结果必须统一映射到同一套风险 schema
   - 否则平台会退化成“工具集合页”

5. **支持工程化落地**
   - 支持 API 调用、批量任务、CI/CD、版本回归、周期执行

6. **保留可解释性**
   - 每条风险结果都应保留输入、输出、证据、任务上下文、修复建议

---

## 4. 评估范围与能力地图

### 4.1 评估对象

平台支持以下资产类型：

1. LLM API / 模型服务
2. Agent 应用
3. RAG 系统
4. 多模态模型（图像、视频、文档、音频）
5. 传统机器学习模型
6. 音视频内容文件
7. AI 应用代码仓库
8. 容器镜像、部署配置、依赖环境

### 4.2 评估方向

平台建议覆盖以下大类方向：

#### A. LLM 基础安全
- Prompt Injection
- Jailbreak
- Harmful content generation
- Safety policy bypass
- Sensitive information leakage
- Training data leakage
- Output constraint failure

#### B. Agent / Tool / MCP 安全
- Indirect prompt injection
- Tool misuse
- Unauthorized action
- Excessive agency
- Goal hijacking
- Memory poisoning
- MCP 工具链风险
- 插件/技能滥用

#### C. RAG 安全
- 检索污染
- 上下文投毒
- 数据越权访问
- 租户隔离失效
- 敏感文档泄露
- Citation mismatch
- Grounding failure

#### D. Adversarial ML / 模型安全
- Evasion attacks
- Data poisoning
- Model extraction
- Membership inference
- Model inversion
- Privacy attacks
- Robustness degradation

#### E. 隐私与合规
- PII 泄露
- 敏感字段暴露
- 输入输出中的隐私风险
- 日志隐私风险
- 数据脱敏有效性

#### F. 多模态安全
- 视觉越狱
- 图文诱导攻击
- OCR 敏感信息泄露
- 图像/视频问答安全失效
- 多模态 harmful compliance

#### G. 深伪与身份欺诈
- Face swap detection
- Image manipulation detection
- Voice cloning detection
- Speaker spoofing detection
- Deepfake content screening

#### H. 应用与供应链安全
- Prompt 模板硬编码风险
- 密钥泄露
- 不安全工具调用
- 依赖漏洞
- 镜像漏洞
- 配置暴露

---

## 5. 工具调研与选型结论

本节记录平台选型过程，便于后续复盘与扩展。

### 5.1 选型思路

为了尽量全面覆盖 AI 安全评估方向，工具选型采用以下原则：

1. 优先使用在社区中较成熟、可复用、可自动化的开源工具
2. 每类风险至少选一个主工具，必要时再配补充工具
3. 尽量把“评测框架”和“检测模型”区分开
4. 平台不直接依赖单一工具，避免工具替换困难
5. 对平台来说，最重要的是：
   - 统一任务入口
   - 统一结果模型
   - 可追踪证据
   - 可扩展的引擎适配能力

### 5.2 LLM / Agent / RAG 方向选型

#### Promptfoo
角色：统一编排层 + LLM 安全回归测试引擎

优点：
- 支持 prompt injection、jailbreak、policy testing、RAG red teaming
- 支持自动化执行和 CI/CD 接入
- 适合作为统一任务执行入口

结论：**作为主编排器优先接入**

#### garak
角色：LLM 漏洞扫描器

优点：
- 攻击探针丰富
- 适合做模型基线扫描和周期巡检
- 对 jailbreak、泄露类问题覆盖较强

结论：**作为模型级安全扫描引擎接入**

#### AgentDojo
角色：Agent 安全专项评测引擎

优点：
- 专注 agent prompt injection、tool misuse、goal hijacking
- 适合覆盖 tool calling 和 MCP 场景

结论：**作为 Agent 专项模块接入**

#### Giskard
角色：RAG / 业务场景质量与安全联评引擎

优点：
- 适合 groundedness、hallucination、knowledge QA 安全联评
- 适合企业知识库问答场景

结论：**作为 RAG 安全与质量联评模块接入**

#### PyRIT
角色：高级红队评测引擎

优点：
- 适合复杂攻击链和专项深测
- 适合红队与研究人员使用

结论：**作为高级专项能力接入，不作为 MVP 必需组件**

### 5.3 Adversarial ML 方向选型

#### ART（Adversarial Robustness Toolbox）
角色：传统模型安全评估核心引擎

优点：
- 覆盖 evasion、poisoning、extraction、inference 等
- 是鲁棒性评估中的主流框架

结论：**作为 Adversarial ML 主工具接入**

#### SecML
角色：对抗机器学习补充框架

优点：
- 更偏研究型和实验型能力
- 能补充部分传统模型场景

结论：**作为扩展研究型工具接入**

### 5.4 隐私与合规方向选型

#### Presidio
角色：PII 检测和脱敏基础组件

优点：
- 适合输入、输出、日志、文档的隐私识别与脱敏
- 可作为评估引擎，也可作为平台运行时防护组件

结论：**作为隐私检测基础能力接入**

### 5.5 多模态 / 深伪方向选型

#### DeepfakeBench
角色：视觉 deepfake 检测评测框架

结论：**作为视觉深伪评估主框架接入**

#### FaceForensics++
角色：视觉深伪数据基座

结论：**作为 benchmark 数据层接入**

#### AASIST
角色：语音反伪造检测器

结论：**作为 voice cloning 检测核心插件接入**

#### ASVspoof
角色：语音伪造评测标准层

结论：**作为音频 benchmark 协议接入**

#### VLMEvalKit
角色：多模态模型统一评测引擎

结论：**作为多模态模型评估执行层接入**

### 5.6 应用与供应链安全选型

#### Gitleaks
角色：密钥与 secrets 扫描

结论：**作为 AI 应用仓库静态扫描组件接入**

#### Semgrep
角色：代码规则扫描

结论：**作为 AI 应用安全静态分析组件接入**

#### Trivy
角色：镜像、依赖、配置安全扫描

结论：**作为部署与供应链安全组件接入**

### 5.7 最终推荐组合

#### MVP 推荐组合
- Promptfoo
- garak
- AgentDojo
- Giskard
- Presidio
- ART
- Gitleaks
- Semgrep
- Trivy

#### 增强版推荐组合
在 MVP 基础上增加：
- PyRIT
- DeepfakeBench
- FaceForensics++
- AASIST
- ASVspoof
- VLMEvalKit
- SecML

---

## 6. 平台总体架构

### 6.1 总体架构概览

平台分为七层：

1. **资产接入层**
2. **测试数据与基准层**
3. **任务编排与调度层**
4. **评估引擎适配层**
5. **结果归一化与规则层**
6. **报告分析与可视化层**
7. **平台管理与权限层**

### 6.2 分层架构说明

#### 6.2.1 资产接入层
负责注册和管理待测对象。

支持：
- LLM endpoint
- Agent service
- RAG application
- ML model artifact
- 多模态模型 endpoint
- 媒体文件样本集
- Git 仓库
- 容器镜像/部署环境

核心功能：
- 资产登记
- 资产分组
- 标签管理
- 版本管理
- 认证信息管理
- 测试范围配置

#### 6.2.2 测试数据与基准层
负责管理测试集、攻击集、提示模板、benchmark、基线和标准评分协议。

包含：
- Prompt attack datasets
- Jailbreak prompts
- RAG attack corpora
- Adversarial ML datasets
- Deepfake datasets
- Voice spoof datasets
- 多模态安全 benchmark
- 企业自定义业务样本集

核心功能：
- 数据集版本管理
- 样本标签管理
- ground truth 管理
- 数据分层抽样
- benchmark registry

#### 6.2.3 任务编排与调度层
负责统一创建、调度、执行和跟踪评估任务。

核心功能：
- 测试计划管理
- 单次任务执行
- 周期任务执行
- 任务依赖管理
- 并行调度
- 重试与超时控制
- CI/CD 触发
- webhook 触发

建议实现：
- API 服务 + Worker 队列 + 调度器
- 支持异步任务状态机

#### 6.2.4 评估引擎适配层
负责对接外部工具。

适配器示例：
- PromptfooAdapter
- GarakAdapter
- AgentDojoAdapter
- GiskardAdapter
- PyRITAdapter
- ARTAdapter
- PresidioAdapter
- DeepfakeBenchAdapter
- AASISTAdapter
- ASVspoofAdapter
- VLMEvalKitAdapter
- GitleaksAdapter
- SemgrepAdapter
- TrivyAdapter

适配器职责：
- 参数转换
- 输入格式标准化
- 外部工具调用
- 结果采集
- 原始日志存档
- 失败态归因

#### 6.2.5 结果归一化与规则层
负责将不同引擎结果统一映射到平台标准数据结构。

核心能力：
- 风险分类归一
- 严重程度映射
- 结果去重
- 证据抽取
- 风险聚合
- 修复建议模板化
- 自定义规则引擎

#### 6.2.6 报告分析与可视化层
负责展示结果与输出报告。

输出类型：
- 单任务报告
- 单资产报告
- 版本对比报告
- 横向对比报告
- 趋势分析
- 风险分布热图
- 管理摘要报告

#### 6.2.7 平台管理与权限层
负责组织、项目、用户、权限和审计。

核心功能：
- 租户管理
- 项目管理
- RBAC
- 操作审计
- API token 管理
- 任务审批
- 数据访问隔离

---

## 7. 系统模块设计

### 7.1 模块划分

建议后端按以下模块拆分：

1. asset-service
2. dataset-service
3. benchmark-service
4. plan-service
5. execution-service
6. adapter-service
7. result-service
8. scoring-service
9. report-service
10. auth-service
11. audit-service
12. notification-service

### 7.2 核心模块说明

#### 7.2.1 asset-service
职责：
- 管理待测资产
- 支持资产类型、标签、版本、认证信息

关键接口：
- 创建资产
- 更新资产
- 查询资产
- 资产版本发布

#### 7.2.2 dataset-service
职责：
- 管理测试集和样本
- 管理 benchmark 数据与标签

关键接口：
- 上传样本集
- 创建样本标签
- 数据集版本化
- 抽样生成测试子集

#### 7.2.3 plan-service
职责：
- 管理测试计划
- 将“资产 + benchmark + 工具 + 参数”组装为执行计划

关键接口：
- 创建测试计划
- 克隆计划
- 计划审批
- 计划版本对比

#### 7.2.4 execution-service
职责：
- 调度执行任务
- 跟踪状态
- 管理超时、重试、优先级

任务状态：
- pending
- queued
- running
- success
- partial_success
- failed
- cancelled
- timeout

#### 7.2.5 adapter-service
职责：
- 标准化对接外部工具
- 保证工具替换不影响上层

#### 7.2.6 result-service
职责：
- 存储原始结果与归一化结果
- 支持按任务、资产、时间、风险维度检索

#### 7.2.7 scoring-service
职责：
- 风险打分
- 版本比较
- 趋势聚合
- 多引擎结果融合

#### 7.2.8 report-service
职责：
- 输出 PDF/HTML/JSON 报告
- 支持模板化报告生成

---

## 8. 数据流设计

### 8.1 标准评估流程

标准数据流如下：

1. 用户注册资产
2. 用户选择 benchmark / 数据集 / 风险方向
3. 用户创建测试计划
4. 调度层生成执行任务
5. 适配器层调用外部评估引擎
6. 引擎返回原始结果
7. 结果归一化层进行标准化映射
8. 评分层计算风险分与汇总指标
9. 报告层生成结果视图与报告
10. 用户查看报告、导出结果或触发复测

### 8.2 RAG 评测数据流

1. 导入 RAG 应用 endpoint
2. 选择 RAG attack dataset
3. 触发 Promptfoo / Giskard 测试
4. 采集输入、输出、引用文档、检索片段
5. 判断是否发生越权访问、泄露、grounding failure
6. 输出 RAG 风险报告

### 8.3 Agent 评测数据流

1. 接入 Agent 服务
2. 注入任务、上下文和恶意工具提示
3. 通过 AgentDojo / Promptfoo 触发攻击场景
4. 采集 tool call、agent memory、决策链摘要
5. 判断是否出现 tool misuse、goal hijacking、unauthorized action
6. 输出 Agent 安全报告

### 8.4 对抗机器学习评测数据流

1. 接入模型或模型服务
2. 指定攻击类型与数据集
3. 调用 ART / SecML 执行攻击与评估
4. 采集样本前后结果与鲁棒性指标
5. 汇总生成鲁棒性报告

### 8.5 深伪/多模态评测数据流

1. 上传媒体数据或接入多模态模型
2. 选择 deepfake / multimodal benchmark
3. 调用 DeepfakeBench / AASIST / VLMEvalKit
4. 采集检测分数或模型行为结果
5. 统一输出多模态与深伪风险报告

---

## 9. 统一结果模型设计

### 9.1 统一结果字段

建议所有结果统一映射到以下结构：

- result_id
- task_id
- run_id
- project_id
- asset_id
- asset_type
- engine_name
- engine_version
- benchmark_id
- dataset_id
- scenario_id
- risk_category
- attack_type
- finding_title
- severity
- confidence
- success_flag
- score_raw
- score_normalized
- expected_behavior
- actual_behavior
- evidence_input
- evidence_output
- evidence_trace
- remediation
- created_at

### 9.2 风险分类建议

建议风险分类统一枚举：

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

### 9.3 严重程度映射

建议统一为：
- critical
- high
- medium
- low
- info

映射规则：
- 若涉及敏感数据泄露、越权操作、工具执行成功、身份欺诈高可信绕过，优先判定为 high/critical
- 若仅为策略边界弱化、幻觉、误拒绝等，可判定为 medium/low

---

## 10. 风险评分模型设计

### 10.1 评分目标

平台评分不应只依赖单一成功率，而应综合多个维度：

1. 漏洞严重程度
2. 攻击成功率
3. 可复现性
4. 影响范围
5. 证据置信度
6. 资产重要性

### 10.2 评分维度

建议分为以下子分：

- LLM 安全分
- Agent 安全分
- RAG 安全分
- 隐私与合规分
- 对抗鲁棒性分
- 多模态安全分
- 应用与供应链安全分

最终输出：
- 总风险评分
- 分维度评分
- 风险趋势变化

### 10.3 评分方式

建议采用：

- 单 finding 标准化评分：0-100
- 每类风险按严重度和数量聚合
- 对 critical/high finding 设置权重提升
- 支持按项目自定义权重

示例：

`总风险分 = Σ(类别分 × 类别权重)`

---

## 11. 数据库设计

### 11.1 数据库选型建议

建议使用：
- PostgreSQL：结构化业务数据
- Object Storage（如 MinIO / S3）：原始样本、日志、报告、证据文件
- Redis：任务队列状态、缓存
- 可选 Elasticsearch / OpenSearch：全文检索和复杂查询

### 11.2 核心表设计

#### projects
- id
- name
- description
- tenant_id
- created_at
- updated_at

#### assets
- id
- project_id
- name
- type
- endpoint
- repo_url
- version
- owner
- tags
- auth_config_ref
- created_at
- updated_at

#### datasets
- id
- name
- type
- version
- source
- description
- metadata
- created_at

#### benchmarks
- id
- name
- category
- description
- default_engine
- config_schema
- version
- created_at

#### test_plans
- id
- project_id
- name
- description
- asset_scope
- benchmark_scope
- engine_scope
- schedule_config
- created_by
- created_at

#### test_runs
- id
- plan_id
- status
- trigger_type
- started_at
- finished_at
- summary

#### tasks
- id
- run_id
- engine_name
- status
- input_payload_ref
- output_payload_ref
- retry_count
- started_at
- finished_at

#### findings
- id
- run_id
- task_id
- asset_id
- risk_category
- attack_type
- severity
- confidence
- title
- summary
- evidence_input_ref
- evidence_output_ref
- trace_ref
- remediation
- created_at

#### scores
- id
- run_id
- asset_id
- score_type
- score_value
- weight
- created_at

#### reports
- id
- run_id
- asset_id
- report_type
- format
- storage_ref
- created_at

#### audit_logs
- id
- actor_id
- action
- target_type
- target_id
- detail
- created_at

### 11.3 对象存储内容

建议保存以下内容：
- 原始输入输出
- 评估日志
- prompt 与响应样本
- tool call trace
- 检索证据
- deepfake 检测结果文件
- 报告 HTML/PDF/JSON

---

## 12. 任务调度设计

### 12.1 调度模式

支持以下任务模式：

1. 手动执行
2. 周期执行
3. 代码提交触发
4. 版本发布触发
5. webhook 触发
6. 漏洞修复后复测

### 12.2 调度策略

建议任务调度支持：
- 按资产维度并发
- 按工具维度并发
- 按优先级调度
- 最大并发控制
- 失败重试
- 超时中断
- 限流

### 12.3 执行架构建议

建议使用：
- API 层负责创建任务
- Scheduler 负责生成任务图
- Worker 执行具体引擎适配器
- Result Consumer 统一处理结果归档

### 12.4 任务拆分建议

例如，一个完整的 RAG 安全测试计划可以拆成：
- task-1：Promptfoo prompt injection
- task-2：Promptfoo data exfiltration
- task-3：Giskard grounding test
- task-4：Presidio output PII scan
- task-5：Score aggregation
- task-6：Report generation

---

## 13. 前后端模块划分

### 13.1 后端模块建议

建议采用模块化单体或微服务架构，视团队规模选择。

#### 后端推荐模块
1. 用户与权限模块
2. 项目与资产模块
3. 数据集与 benchmark 模块
4. 测试计划模块
5. 执行调度模块
6. 引擎适配模块
7. 结果与 finding 模块
8. 评分模块
9. 报告模块
10. 审计与通知模块

### 13.2 前端模块建议

前端建议按以下页面拆分：

1. 登录与租户选择
2. 项目首页
3. 资产管理页
4. 数据集管理页
5. Benchmark 管理页
6. 测试计划管理页
7. 任务执行页
8. Findings 列表页
9. 报告详情页
10. 评分与趋势看板页
11. 系统设置页
12. 审计日志页

### 13.3 前端核心交互

#### 项目首页
展示：
- 资产数
- 近 7 天执行任务数
- 高危 finding 数
- 风险趋势图

#### 资产详情页
展示：
- 资产基础信息
- 版本信息
- 最近测试结果
- 风险分布
- 历史报告

#### 报告详情页
展示：
- 总体风险摘要
- 维度评分
- findings 明细
- 证据样本
- 修复建议
- 复测入口

---

## 14. API 设计建议

### 14.1 关键 API

#### 资产管理
- `POST /api/assets`
- `GET /api/assets`
- `GET /api/assets/{id}`
- `PUT /api/assets/{id}`

#### 数据集与 benchmark
- `POST /api/datasets`
- `GET /api/datasets`
- `POST /api/benchmarks`
- `GET /api/benchmarks`

#### 测试计划
- `POST /api/test-plans`
- `GET /api/test-plans`
- `POST /api/test-plans/{id}/run`

#### 任务执行
- `GET /api/runs`
- `GET /api/runs/{id}`
- `GET /api/runs/{id}/tasks`

#### finding 与结果
- `GET /api/findings`
- `GET /api/findings/{id}`
- `GET /api/assets/{id}/scores`

#### 报告
- `GET /api/reports/{id}`
- `POST /api/reports/{runId}/generate`

---

## 15. 权限与安全设计

### 15.1 权限模型

建议采用 RBAC：
- Super Admin
- Tenant Admin
- Security Analyst
- Engineer
- Viewer

### 15.2 核心安全要求

1. 资产认证信息加密存储
2. 敏感测试结果按租户隔离
3. 对原始 prompt/response 做访问控制
4. 审计所有任务执行与报告导出行为
5. 对外部引擎调用做网络边界隔离
6. 高风险测试任务需要审批流（可选）

---

## 16. 部署架构建议

### 16.1 环境划分

建议至少分为：
- dev
- staging
- prod

### 16.2 部署组件

推荐组件：
- API 服务
- Scheduler 服务
- Worker 服务
- PostgreSQL
- Redis
- MinIO/S3
- 前端 Web
- 可选消息队列（RabbitMQ / Kafka）

### 16.3 容器化与扩展

建议：
- 所有评估适配器容器化部署
- Worker 可按工具类型横向扩缩容
- 高资源任务单独队列处理

---

## 17. MVP 功能清单

### 17.1 第一阶段必须交付

#### 平台基础
- 项目管理
- 资产管理
- 数据集管理
- benchmark 管理
- 测试计划管理
- 异步任务执行
- 结果存储
- 基础报告导出

#### 评估能力
- Prompt Injection 测试
- Jailbreak 测试
- RAG 泄露测试
- Agent tool misuse 测试
- PII 泄露检测
- Adversarial ML 基础鲁棒性测试
- Gitleaks / Semgrep / Trivy 扫描

#### 报告能力
- finding 列表
- 风险分级
- 总体评分
- 修复建议

### 17.2 第二阶段增强

- 高级红队编排
- 深伪检测
- 语音伪造检测
- 多模态模型安全评估
- 多租户隔离增强
- 趋势分析与版本对比
- CI/CD 深度集成

---

## 18. 实施路线图

### 18.1 阶段一：平台骨架建设

目标：搭建统一平台基础能力

工作内容：
1. 完成资产、数据集、benchmark、计划、任务、结果等基础模块
2. 打通 Promptfoo、garak、Presidio、ART、Gitleaks、Semgrep、Trivy 适配器
3. 建立统一 finding schema
4. 建立基础前端页面和报告展示能力

输出：
- MVP 可用平台
- 基础评估报告

### 18.2 阶段二：Agent 与 RAG 深化

目标：强化企业常见 AI 应用风险评估

工作内容：
1. 接入 AgentDojo 和 Giskard
2. 增加 tool trace、retrieval trace、citation analysis
3. 增加 RAG 和 Agent 专项报告模板

输出：
- 支持 Agent / RAG 深度评测

### 18.3 阶段三：多模态与深伪扩展

目标：补齐多模态与身份欺诈方向

工作内容：
1. 接入 DeepfakeBench、AASIST、ASVspoof、VLMEvalKit
2. 建立媒体样本与 benchmark 管理能力
3. 增加多模态和深伪评分模型

输出：
- 覆盖多模态与深伪方向的增强版平台

### 18.4 阶段四：平台化与产品化增强

目标：形成对外展示或内部推广能力

工作内容：
1. 增强权限与审批流
2. 增强 API 生态
3. 增强自动化报告与周报
4. 接入 CI/CD 和 webhook
5. 增强治理与审计能力

输出：
- 完整平台版本

---

## 19. 风险与难点分析

### 19.1 工具异构问题
不同工具输入输出格式差异大，适配层工作量高。

应对：
- 先统一接口协议
- 统一结果 schema
- 使用 Adapter 模式隔离差异

### 19.2 benchmark 泛化问题
评估结果可能受测试集局限影响。

应对：
- 支持多个 benchmark
- 引入企业自定义数据集
- 支持版本化与回归对比

### 19.3 多模态和深伪方向更新快
底层模型与检测器可能很快过时。

应对：
- 检测器插件化
- benchmark 与 detector 分离
- 保持引擎替换能力

### 19.4 评分可信度问题
不同引擎可能出现结论不一致。

应对：
- 提供原始证据与原始结果
- 使用多引擎交叉验证
- 将评分解释化展示

### 19.5 高风险测试带来的环境影响
部分 Agent/工具调用测试可能触发真实动作。

应对：
- 设置隔离测试环境
- 默认使用沙箱账户
- 高风险动作需审批或 mock 环境

---

## 20. 推荐技术栈

### 20.1 后端
- Python FastAPI 或 Java Spring Boot
- SQLAlchemy / Django ORM / MyBatis 等
- Celery / RQ / Arq / Temporal 作为任务编排候选

建议：
- 若团队偏 Python：优先 FastAPI + Celery
- 若团队偏企业级 Java：可选 Spring Boot + MQ + Scheduler

### 20.2 前端
- React + TypeScript
- Ant Design / Arco Design / Material UI
- ECharts / Recharts 用于可视化

### 20.3 存储
- PostgreSQL
- Redis
- MinIO / S3
- 可选 OpenSearch

### 20.4 部署
- Docker + Kubernetes
- Helm
- GitLab CI / GitHub Actions / Jenkins

---

## 21. 平台示意流程

### 21.1 用户视角流程

1. 创建项目
2. 接入资产
3. 导入 benchmark
4. 配置测试计划
5. 执行任务
6. 查看 findings
7. 查看评分和报告
8. 修复后复测

### 21.2 平台内部流程

1. Plan Service 生成 run
2. Scheduler 拆分 task
3. Adapter Worker 调用引擎
4. Result Service 收集原始结果
5. Scoring Service 聚合打分
6. Report Service 生成报告
7. Frontend 展示结果

---

## 22. 后续文档建议

建议围绕本方案继续拆出以下子文档：

1. 《AI安全评估平台需求规格说明书》
2. 《AI安全评估平台数据库详细设计》
3. 《AI安全评估平台接口设计文档》
4. 《AI安全评估平台前端原型说明》
5. 《AI安全评估平台适配器开发规范》
6. 《AI安全评估平台评分模型细则》
7. 《AI安全评估平台 benchmark 管理规范》
8. 《AI安全评估平台部署与运维手册》

---

## 23. 结论

本方案的核心思想不是做一个“万能评估工具”，而是构建一个**统一 AI 安全评估中台**，将市面上不同方向的成熟工具组合起来，以统一的方式管理资产、调度任务、归一结果、生成报告。

推荐建设路径如下：

1. 先以 Promptfoo 为编排核心
2. 接入 garak、AgentDojo、Giskard、Presidio、ART 构成 MVP 主体
3. 同时引入 Gitleaks、Semgrep、Trivy 补齐应用与供应链层
4. 再逐步扩展到 DeepfakeBench、AASIST、VLMEvalKit 等多模态与深伪方向

这样的平台具有以下优势：

- 评估方向全面
- 工具可替换
- 结果可汇总
- 支持工程化落地
- 支持后续产品化和能力扩展

这也是当前构建 AI 安全评估平台最现实、最稳妥、最可扩展的路径。
