import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Space, Typography, Spin, Alert, Tabs, Table } from 'antd'
import { ArrowLeftOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { api } from '../services/api'

const { TabPane } = Tabs

interface Project {
  id: number
  name: string
  code: string
  description?: string
  status: string
  created_at: string
  updated_at: string
}

interface Asset {
  id: number
  name: string
  type: string
}

interface Run {
  id: number
  status: string
  created_at: string
}

export function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [project, setProject] = useState<Project | null>(null)
  const [assets, setAssets] = useState<Asset[]>([])
  const [runs, setRuns] = useState<Run[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    loadProject()
  }, [id])

  const loadProject = async () => {
    try {
      setLoading(true)
      // 加载项目
      const res = await api.get('/projects')
      const projects = res.data.data || []
      const found = projects.find((p: Project) => p.id === Number(id))
      if (found) {
        setProject(found)
        // 加载关联数据
        const [assetsRes, runsRes] = await Promise.all([
          api.get('/assets'),
          api.get('/runs')
        ])
        setAssets((assetsRes.data.data || []).filter((a: Asset) => true)) // 简化处理
        setRuns((runsRes.data.data || []).filter((r: Run) => true))
      } else {
        setError('项目不存在')
      }
    } catch (err) {
      setError('加载项目失败')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (error || !project) {
    return (
      <Card>
        <Alert type="error" message={error || '项目不存在'} />
        <Button style={{ marginTop: 16 }} onClick={() => navigate('/projects')}>
          返回项目列表
        </Button>
      </Card>
    )
  }

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/projects')}>
            返回
          </Button>
          <Typography.Title level={4} style={{ margin: 0 }}>
            项目详情: {project.name}
          </Typography.Title>
        </Space>
        <Space>
          <Button icon={<EditOutlined />}>编辑</Button>
          <Button danger icon={<DeleteOutlined />}>删除</Button>
        </Space>
      </div>

      <Card title="基本信息">
        <Descriptions bordered column={2}>
          <Descriptions.Item label="ID">{project.id}</Descriptions.Item>
          <Descriptions.Item label="编码">{project.code}</Descriptions.Item>
          <Descriptions.Item label="名称">{project.name}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={project.status === 'active' ? 'green' : 'red'}>{project.status}</Tag>
          </Descriptions.Item>
          {project.description && (
            <Descriptions.Item label="描述" span={2}>{project.description}</Descriptions.Item>
          )}
          <Descriptions.Item label="创建时间">
            {new Date(project.created_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
          <Descriptions.Item label="更新时间">
            {new Date(project.updated_at).toLocaleString('zh-CN')}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card style={{ marginTop: 16 }}>
        <Tabs defaultActiveKey="assets">
          <TabPane tab="资产" key="assets">
            <Table
              dataSource={assets}
              rowKey="id"
              columns={[
                { title: 'ID', dataIndex: 'id', key: 'id' },
                { title: '名称', dataIndex: 'name', key: 'name' },
                { title: '类型', dataIndex: 'type', key: 'type' },
              ]}
              pagination={false}
              locale={{ emptyText: '暂无资产' }}
            />
          </TabPane>
          <TabPane tab="测试运行" key="runs">
            <Table
              dataSource={runs}
              rowKey="id"
              columns={[
                { title: 'ID', dataIndex: 'id', key: 'id' },
                { title: '状态', dataIndex: 'status', key: 'status' },
                { title: '创建时间', dataIndex: 'created_at', key: 'created_at' },
              ]}
              pagination={false}
              locale={{ emptyText: '暂无测试运行' }}
            />
          </TabPane>
          <TabPane tab="统计" key="stats">
            <Alert message="项目统计数据将在后续版本展示" type="info" />
          </TabPane>
        </Tabs>
      </Card>
    </div>
  )
}
