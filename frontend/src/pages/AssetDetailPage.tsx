import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Space, Typography, Spin, Alert } from 'antd'
import { ArrowLeftOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { api } from '../services/api'

const ASSET_TYPE_LABELS: Record<string, string> = {
  rag_system: 'RAG系统',
  git_repo: 'Git仓库',
  container_image: '容器镜像',
  llm_api: 'LLM API',
  model_endpoint: '模型端点',
}

interface Asset {
  id: number
  project_id: number
  name: string
  type: string
  endpoint?: string
  repo_url?: string
  image_ref?: string
  tags?: string
  created_at: string
  updated_at: string
}

export function AssetDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [asset, setAsset] = useState<Asset | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    loadAsset()
  }, [id])

  const loadAsset = async () => {
    try {
      setLoading(true)
      const res = await api.get(`/assets`)
      const assets = res.data.data || []
      const found = assets.find((a: Asset) => a.id === Number(id))
      if (found) {
        setAsset(found)
      } else {
        setError('资产不存在')
      }
    } catch (err) {
      setError('加载资产失败')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async () => {
    if (!asset) return
    if (!confirm(`确定要删除资产 "${asset.name}" 吗？`)) return
    try {
      await api.delete(`/assets/${asset.id}`)
      navigate('/assets')
    } catch (err) {
      setError('删除失败')
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (error || !asset) {
    return (
      <Card>
        <Alert type="error" message={error || '资产不存在'} />
        <Button style={{ marginTop: 16 }} onClick={() => navigate('/assets')}>
          返回资产列表
        </Button>
      </Card>
    )
  }

  const renderTags = () => {
    if (!asset.tags) return null
    return asset.tags.split(',').map((tag, i) => (
      <Tag key={i} color="blue">{tag.trim()}</Tag>
    ))
  }

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/assets')}>
            返回
          </Button>
          <Typography.Title level={4} style={{ margin: 0 }}>
            资产详情: {asset.name}
          </Typography.Title>
        </Space>
        <Space>
          <Button icon={<EditOutlined />}>编辑</Button>
          <Button danger icon={<DeleteOutlined />} onClick={handleDelete}>删除</Button>
        </Space>
      </div>

      <Card title="基本信息">
        <Descriptions bordered column={2}>
          <Descriptions.Item label="ID">{asset.id}</Descriptions.Item>
          <Descriptions.Item label="名称">{asset.name}</Descriptions.Item>
          <Descriptions.Item label="类型">
            <Tag color="blue">{ASSET_TYPE_LABELS[asset.type] || asset.type}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="项目ID">{asset.project_id}</Descriptions.Item>
          {asset.endpoint && (
            <Descriptions.Item label="Endpoint" span={2}>{asset.endpoint}</Descriptions.Item>
          )}
          {asset.repo_url && (
            <Descriptions.Item label="Repo URL" span={2}>
              <a href={asset.repo_url} target="_blank" rel="noopener noreferrer">{asset.repo_url}</a>
            </Descriptions.Item>
          )}
          {asset.image_ref && (
            <Descriptions.Item label="Image Ref" span={2}>{asset.image_ref}</Descriptions.Item>
          )}
          {asset.tags && (
            <Descriptions.Item label="标签" span={2}>{renderTags()}</Descriptions.Item>
          )}
          <Descriptions.Item label="创建时间">
            {new Date(asset.created_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
          <Descriptions.Item label="更新时间">
            {new Date(asset.updated_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="关联信息" style={{ marginTop: 16 }}>
        <Alert message="此资产的相关测试运行和Findings将在后续版本展示" type="info" />
      </Card>
    </div>
  )
}
