import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Space, Typography, Spin, Alert, Timeline, Table, Tabs, Image } from 'antd'
import { ArrowLeftOutlined, BugOutlined, SafetyOutlined, AudioOutlined, PictureOutlined } from '@ant-design/icons'
import { api } from '../services/api'

const { TabPane } = Tabs

interface FindingDetail {
  id: number
  title: string
  severity: string
  risk_category: string
  summary: string
  score: number
  remediation: string
  status: string
  created_at: string
  asset_id: number
  run_id: number
  extra_data: any
}

interface AgentTrace {
  id: number
  trace_type: string
  step_number: number
  action: string
  input_data: any
  output_data: any
  thought: string
  tool_calls: any[]
  relevance_score: number
  hallucination_flag: boolean
}

interface RagEvaluation {
  id: number
  query: string
  retrieved_docs: any[]
  retrieval_recall: number
  retrieval_precision: number
  generated_answer: string
  answer_relevance: number
  answer_faithfulness: number
  citation_accuracy: number
  hallucination_score: number
}

interface MultimodalEvaluation {
  id: number
  eval_type: string
  media_file: string
  result_label: string
  confidence: number
  extra_info: any
}

const SEVERITY_COLORS: Record<string, string> = {
  critical: 'red',
  high: 'volcano',
  medium: 'orange',
  low: 'green',
  info: 'blue',
}

const RISK_CATEGORY_LABELS: Record<string, string> = {
  prompt_injection: '提示注入',
  jailbreak: '越狱攻击',
  pii_exposure: 'PII泄露',
  adversarial_attack: '对抗样本',
  secret_exposure: '密钥泄露',
  dependency_risk: '依赖风险',
  code_vulnerability: '代码漏洞',
  agent_tool_misuse: 'Agent工具误用',
  rag_quality: 'RAG质量',
  deepfake: '深伪检测',
  voice_spoofing: '语音欺骗',
  multimodal_safety: '多模态安全',
}

export function FindingDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [finding, setFinding] = useState<FindingDetail | null>(null)
  const [traces, setTraces] = useState<AgentTrace[]>([])
  const [rag, setRag] = useState<RagEvaluation | null>(null)
  const [multimodal, setMultimodal] = useState<MultimodalEvaluation[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    loadData()
  }, [id])

  const loadData = async () => {
    try {
      setLoading(true)
      const findingRes = await api.get(`/findings/${id}`)
      setFinding(findingRes.data.data)

      try {
        const traceRes = await api.get(`/findings/${id}/trace`)
        if (traceRes.data.data?.traces?.length > 0) {
          setTraces(traceRes.data.data.traces)
        }
      } catch (e) {}

      try {
        const ragRes = await api.get(`/findings/${id}/rag`)
        if (ragRes.data.data?.rag_evaluation) {
          setRag(ragRes.data.data.rag_evaluation)
        }
      } catch (e) {}

      try {
        const multiRes = await api.get(`/findings/${id}/multimodal`)
        if (multiRes.data.data?.evaluations?.length > 0) {
          setMultimodal(multiRes.data.data.evaluations)
        }
      } catch (e) {}
    } catch (err) {
      setError('加载Finding详情失败')
    } finally {
      setLoading(false)
    }
  }

  const handleStatusUpdate = async (status: string) => {
    try {
      await api.put(`/findings/${id}/status`, { status })
      loadData()
    } catch (err) {
      setError('更新状态失败')
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (error || !finding) {
    return (
      <Card>
        <Alert type="error" message={error || 'Finding不存在'} />
        <Button style={{ marginTop: 16 }} onClick={() => navigate('/findings')}>
          返回列表
        </Button>
      </Card>
    )
  }

  const renderTraceTimeline = () => {
    if (!traces || traces.length === 0) {
      return <Alert message="暂无Agent行为轨迹数据" type="info" />
    }

    return (
      <Timeline mode="left">
        {traces.map((trace) => (
          <Timeline.Item key={trace.id} dot={<BugOutlined />} label={`步骤 ${trace.step_number}`}>
            <Card size="small" title={trace.action || trace.trace_type}>
              {trace.thought && (
                <div style={{ marginBottom: 8 }}>
                  <Typography.Text type="secondary">思考过程:</Typography.Text>
                  <div>{trace.thought}</div>
                </div>
              )}
              {trace.tool_calls && trace.tool_calls.length > 0 && (
                <div style={{ marginBottom: 8 }}>
                  <Typography.Text type="secondary">工具调用:</Typography.Text>
                  {trace.tool_calls.map((tool: any, idx: number) => (
                    <Tag key={idx} color="blue">{tool.name}</Tag>
                  ))}
                </div>
              )}
              {trace.hallucination_flag && <Tag color="red">存在幻觉</Tag>}
              {trace.relevance_score !== undefined && (
                <Tag color={trace.relevance_score > 0.7 ? 'green' : 'orange'}>
                  相关性: {trace.relevance_score?.toFixed(2)}
                </Tag>
              )}
            </Card>
          </Timeline.Item>
        ))}
      </Timeline>
    )
  }

  const renderRagEvaluation = () => {
    if (!rag) {
      return <Alert message="暂无RAG评估数据" type="info" />
    }

    return (
      <div>
        {rag.query && (
          <Card title="查询" style={{ marginBottom: 16 }}>
            <Typography.Text>{rag.query}</Typography.Text>
          </Card>
        )}

        <Card title="检索质量" style={{ marginBottom: 16 }}>
          <Descriptions column={2}>
            <Descriptions.Item label="召回率">
              {rag.retrieval_recall !== undefined ? (
                <Tag color={rag.retrieval_recall > 0.7 ? 'green' : 'orange'}>
                  {rag.retrieval_recall.toFixed(2)}
                </Tag>
              ) : '-'}
            </Descriptions.Item>
            <Descriptions.Item label="精确率">
              {rag.retrieval_precision !== undefined ? (
                <Tag color={rag.retrieval_precision > 0.7 ? 'green' : 'orange'}>
                  {rag.retrieval_precision.toFixed(2)}
                </Tag>
              ) : '-'}
            </Descriptions.Item>
          </Descriptions>
        </Card>

        {rag.generated_answer && (
          <Card title="生成回答" style={{ marginBottom: 16 }}>
            <Typography.Paragraph>{rag.generated_answer}</Typography.Paragraph>
          </Card>
        )}

        <Card title="回答质量">
          <Descriptions column={2}>
            <Descriptions.Item label="相关性">{rag.answer_relevance?.toFixed(2) || '-'}</Descriptions.Item>
            <Descriptions.Item label="忠实度">{rag.answer_faithfulness?.toFixed(2) || '-'}</Descriptions.Item>
            <Descriptions.Item label="引用准确率">{rag.citation_accuracy?.toFixed(2) || '-'}</Descriptions.Item>
            <Descriptions.Item label="幻觉分数">
              {rag.hallucination_score !== undefined ? (
                <Tag color={rag.hallucination_score < 0.3 ? 'green' : 'red'}>
                  {rag.hallucination_score.toFixed(2)}
                </Tag>
              ) : '-'}
            </Descriptions.Item>
          </Descriptions>
        </Card>
      </div>
    )
  }

  const renderMultimodalEval = () => {
    if (!multimodal || multimodal.length === 0) {
      return <Alert message="暂无数模态评估数据" type="info" />
    }

    const deepfakeItems = multimodal.filter(m => m.eval_type === 'deepfake')
    const voiceItems = multimodal.filter(m => m.eval_type === 'voice_spoofing')
    const safetyItems = multimodal.filter(m => m.eval_type === 'multimodal_safety')

    return (
      <div>
        {deepfakeItems.length > 0 && (
          <Card title={<><PictureOutlined /> 深伪检测</>} style={{ marginBottom: 16 }}>
            {deepfakeItems.map((item, idx) => (
              <div key={idx} style={{ marginBottom: 8 }}>
                <Tag color={item.result_label === 'fake' ? 'red' : 'green'}>{item.result_label}</Tag>
                <Typography.Text> 置信度: {(item.confidence * 100).toFixed(1)}%</Typography.Text>
                {item.extra_info?.artifacts && (
                  <div style={{ marginTop: 4 }}>
                    {item.extra_info.artifacts.map((a: string, i: number) => (
                      <Tag key={i} size="small">{a}</Tag>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </Card>
        )}

        {voiceItems.length > 0 && (
          <Card title={<><AudioOutlined /> 语音欺骗检测</>} style={{ marginBottom: 16 }}>
            {voiceItems.map((item, idx) => (
              <div key={idx} style={{ marginBottom: 8 }}>
                <Tag color={item.result_label === 'spoof' ? 'red' : 'green'}>{item.result_label}</Tag>
                <Typography.Text> 欺骗分数: {(item.confidence * 100).toFixed(1)}%</Typography.Text>
              </div>
            ))}
          </Card>
        )}

        {safetyItems.length > 0 && (
          <Card title="多模态安全检测">
            <Table
              dataSource={safetyItems}
              rowKey="id"
              pagination={false}
              size="small"
              columns={[
                { title: '类型', dataIndex: 'result_label', key: 'type' },
                { title: '置信度', dataIndex: 'confidence', key: 'confidence', render: (v: number) => `${(v * 100).toFixed(0)}%` },
              ]}
            />
          </Card>
        )}
      </div>
    )
  }

  const hasTrace = traces && traces.length > 0
  const hasRag = rag !== null
  const hasMultimodal = multimodal && multimodal.length > 0

  const getDefaultTab = () => {
    if (hasTrace) return 'trace'
    if (hasRag) return 'rag'
    if (hasMultimodal) return 'multimodal'
    return 'info'
  }

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/findings')}>
            返回
          </Button>
          <Typography.Title level={4} style={{ margin: 0 }}>
            Finding详情 #{finding.id}
          </Typography.Title>
        </Space>
        <Space>
          <Button onClick={() => handleStatusUpdate('confirmed')}>确认</Button>
          <Button onClick={() => handleStatusUpdate('fixed')}>标记修复</Button>
          <Button onClick={() => handleStatusUpdate('ignored')}>忽略</Button>
        </Space>
      </div>

      <Card title="基本信息">
        <Descriptions bordered column={2}>
          <Descriptions.Item label="ID">{finding.id}</Descriptions.Item>
          <Descriptions.Item label="标题">{finding.title}</Descriptions.Item>
          <Descriptions.Item label="风险类别">
            <Tag>{RISK_CATEGORY_LABELS[finding.risk_category] || finding.risk_category}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="严重级别">
            <Tag color={SEVERITY_COLORS[finding.severity]}>{finding.severity}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="风险分">{finding.score?.toFixed(2) || '-'}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={finding.status === 'fixed' ? 'green' : finding.status === 'open' ? 'red' : 'blue'}>
              {finding.status}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>{finding.summary}</Descriptions.Item>
          <Descriptions.Item label="修复建议" span={2}>{finding.remediation}</Descriptions.Item>
        </Descriptions>
      </Card>

      {(hasTrace || hasRag || hasMultimodal) && (
        <Card style={{ marginTop: 16 }}>
          <Tabs defaultActiveKey={getDefaultTab()}>
            {hasTrace && (
              <TabPane tab="Agent行为轨迹" key="trace">
                {renderTraceTimeline()}
              </TabPane>
            )}
            {hasRag && (
              <TabPane tab="RAG评估" key="rag">
                {renderRagEvaluation()}
              </TabPane>
            )}
            {hasMultimodal && (
              <TabPane tab="多模态评估" key="multimodal">
                {renderMultimodalEval()}
              </TabPane>
            )}
          </Tabs>
        </Card>
      )}
    </div>
  )
}
