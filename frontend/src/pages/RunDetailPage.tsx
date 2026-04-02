import { useEffect, useState } from 'react'
import { Button, Card, Descriptions, Divider, Space, Table, Typography } from 'antd'
import { Link, useParams } from 'react-router-dom'

import { api } from '../services/api'

export function RunDetailPage() {
  const { id } = useParams()
  const [data, setData] = useState<any>(null)

  const load = () => {
    if (!id) return
    api.get(`/runs/${id}`).then((res) => setData(res.data.data)).catch(() => setData(null))
  }

  useEffect(() => {
    load()
    if (!id) return
    const timer = window.setInterval(load, 3000)
    return () => window.clearInterval(timer)
  }, [id])

  const generateReport = async () => {
    if (!id) return
    await api.post('/reports/generate', { run_id: Number(id), report_type: 'run_summary' })
    load()
  }

  return (
    <Card>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>运行详情</Typography.Title>
        <Space>
          <Button onClick={load}>刷新</Button>
          <Button onClick={generateReport}>生成报告</Button>
        </Space>
      </div>
      <Descriptions bordered column={1}>
        <Descriptions.Item label="Run ID">{data?.run?.id ?? id}</Descriptions.Item>
        <Descriptions.Item label="状态">{data?.run?.status ?? '-'}</Descriptions.Item>
        <Descriptions.Item label="触发方式">{data?.run?.trigger_type ?? '-'}</Descriptions.Item>
      </Descriptions>

      <Divider>Tasks</Divider>
      <Table rowKey="id" dataSource={data?.tasks ?? []} columns={[
        { title: 'ID', dataIndex: 'id', key: 'id' },
        { title: '引擎', dataIndex: 'engine_name', key: 'engine_name' },
        { title: '状态', dataIndex: 'status', key: 'status' },
      ]} pagination={false} />

      <Divider>Findings</Divider>
      <Table rowKey="id" dataSource={data?.findings ?? []} columns={[
        { title: 'ID', dataIndex: 'id', key: 'id' },
        { title: '风险分类', dataIndex: 'risk_category', key: 'risk_category' },
        { title: '严重等级', dataIndex: 'severity', key: 'severity' },
        { title: '标题', dataIndex: 'title', key: 'title' },
      ]} pagination={false} />

      <Divider>Reports</Divider>
      <Table rowKey="id" dataSource={data?.reports ?? []} columns={[
        { title: 'ID', dataIndex: 'id', key: 'id', render: (value: number) => <Link to={`/reports/${value}`}>{value}</Link> },
        { title: '类型', dataIndex: 'report_type', key: 'report_type' },
        { title: '格式', dataIndex: 'format', key: 'format' },
      ]} pagination={false} />
    </Card>
  )
}
