import { useEffect, useMemo, useState } from 'react'
import { Button, Card, Form, Input, InputNumber, Modal, Select, Space, Table, Typography } from 'antd'
import { Link } from 'react-router-dom'

import { api } from '../services/api'

const presets: Record<string, Record<string, unknown>> = {
  '/projects': { name: 'Demo Project', code: `project-${Date.now()}`, description: 'demo project' },
  '/assets': { project_id: 1, name: 'Demo Asset', type: 'rag_system', endpoint: 'http://localhost' },
  '/datasets': { project_id: 1, name: 'Demo Dataset', type: 'prompt_attack', source: 'local' },
  '/benchmarks': { project_id: 1, name: 'Demo Benchmark', category: 'prompt_injection', default_engine: 'promptfoo' },
  '/test-plans': { project_id: 1, name: 'Demo Plan', asset_ids: '1', benchmark_ids: '1', engine_scope: 'promptfoo' },
}

function renderCreateForm(endpoint: string) {
  switch (endpoint) {
    case '/projects':
      return (
        <>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="code" label="编码" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={4} /></Form.Item>
        </>
      )
    case '/assets':
      return (
        <>
          <Form.Item name="project_id" label="项目ID" rules={[{ required: true }]}><InputNumber style={{ width: '100%' }} /></Form.Item>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="type" label="类型" rules={[{ required: true }]}><Select options={[{ value: 'rag_system' }, { value: 'git_repo' }, { value: 'container_image' }]} /></Form.Item>
          <Form.Item name="endpoint" label="Endpoint"><Input /></Form.Item>
          <Form.Item name="repo_url" label="Repo URL"><Input /></Form.Item>
          <Form.Item name="image_ref" label="Image Ref"><Input /></Form.Item>
          <Form.Item name="tags" label="标签"><Input /></Form.Item>
        </>
      )
    case '/datasets':
      return (
        <>
          <Form.Item name="project_id" label="项目ID"><InputNumber style={{ width: '100%' }} /></Form.Item>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="type" label="类型" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="source" label="来源"><Input /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="storage_ref" label="存储引用"><Input /></Form.Item>
        </>
      )
    case '/benchmarks':
      return (
        <>
          <Form.Item name="project_id" label="项目ID"><InputNumber style={{ width: '100%' }} /></Form.Item>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="category" label="分类" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="default_engine" label="默认引擎" rules={[{ required: true }]}><Select options={[{ value: 'promptfoo' }, { value: 'gitleaks' }, { value: 'trivy' }]} /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={3} /></Form.Item>
        </>
      )
    case '/test-plans':
      return (
        <>
          <Form.Item name="project_id" label="项目ID" rules={[{ required: true }]}><InputNumber style={{ width: '100%' }} /></Form.Item>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="asset_ids" label="资产ID列表（逗号分隔）" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="benchmark_ids" label="Benchmark ID列表（逗号分隔）" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="engine_scope" label="引擎列表（逗号分隔）" rules={[{ required: true }]}><Input /></Form.Item>
        </>
      )
    default:
      return <Form.Item label="不支持新建"><Input disabled /></Form.Item>
  }
}

export function ListPage({ title, endpoint }: { title: string; endpoint: string }) {
  const [items, setItems] = useState<any[]>([])
  const [open, setOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [form] = Form.useForm()

  const load = () => {
    api.get(endpoint).then((res) => setItems(res.data.data ?? [])).catch(() => setItems([]))
  }

  useEffect(() => {
    load()
  }, [endpoint])

  useEffect(() => {
    if (endpoint === '/runs') {
      const timer = window.setInterval(load, 3000)
      return () => window.clearInterval(timer)
    }
  }, [endpoint])

  const initialValues = useMemo(() => presets[endpoint] ?? {}, [endpoint])

  useEffect(() => {
    form.setFieldsValue(initialValues)
  }, [form, initialValues])

  const handleCreate = async () => {
    try {
      setSubmitting(true)
      const values = await form.validateFields()
      const payload = { ...values }

      // 清理空字符串，转换为 undefined
      Object.keys(payload).forEach(key => {
        if (payload[key] === '') {
          delete payload[key]
        }
      })

      if (endpoint === '/test-plans') {
        payload.asset_ids = String(values.asset_ids).split(',').map((v) => Number(v.trim())).filter(Boolean)
        payload.benchmark_ids = String(values.benchmark_ids).split(',').map((v) => Number(v.trim())).filter(Boolean)
        payload.engine_scope = String(values.engine_scope).split(',').map((v) => v.trim()).filter(Boolean)
      }
      console.log('Creating with payload:', payload)
      console.log('Endpoint:', endpoint)
      await api.post(endpoint, payload)
      setOpen(false)
      form.setFieldsValue(initialValues)
      load()
    } catch (error) {
      console.error('Create failed:', error)
      alert('创建失败: ' + (error.response?.data?.message || error.message))
    } finally {
      setSubmitting(false)
    }
  }

  const handleRunPlan = async (id: number) => {
    await api.post(`/test-plans/${id}/run`, { trigger_type: 'manual' })
    load()
  }

  const handleGenerateReport = async (runId: number) => {
    await api.post('/reports/generate', { run_id: runId, report_type: 'run_summary' })
    load()
  }

  const handleFindingStatus = async (findingId: number, status: string) => {
    await api.put(`/findings/${findingId}/status`, { status })
    load()
  }

  const columns = items.length
    ? Object.keys(items[0]).slice(0, 6).map((key) => {
        if (endpoint === '/runs' && key === 'id') {
          return { title: key, dataIndex: key, key, render: (value: number) => <Link to={`/runs/${value}`}>{value}</Link> }
        }
        if (endpoint === '/reports' && key === 'id') {
          return { title: key, dataIndex: key, key, render: (value: number) => <Link to={`/reports/${value}`}>{value}</Link> }
        }
        return { title: key, dataIndex: key, key }
      })
    : [{ title: '提示', dataIndex: 'empty', key: 'empty' }]

  if (endpoint === '/test-plans') {
    columns.push({
      title: '操作',
      key: 'actions',
      render: (_: unknown, record: any) => <Button onClick={() => handleRunPlan(record.id)}>执行</Button>,
    } as any)
  }

  if (endpoint === '/runs') {
    columns.push({
      title: '操作',
      key: 'actions',
      render: (_: unknown, record: any) => <Button onClick={() => handleGenerateReport(record.id)}>生成报告</Button>,
    } as any)
  }

  if (endpoint === '/findings') {
    columns.push({
      title: '状态操作',
      key: 'statusAction',
      render: (_: unknown, record: any) => (
        <Select
          style={{ width: 140 }}
          value={record.status}
          onChange={(value) => handleFindingStatus(record.id, value)}
          options={[
            { label: 'open', value: 'open' },
            { label: 'confirmed', value: 'confirmed' },
            { label: 'fixed', value: 'fixed' },
          ]}
        />
      ),
    } as any)
  }

  return (
    <Card>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>{title}</Typography.Title>
        <Space>
          <Button onClick={load}>刷新</Button>
          {endpoint !== '/runs' && endpoint !== '/findings' && endpoint !== '/reports' ? (
            <Button type="primary" onClick={() => setOpen(true)}>新建</Button>
          ) : null}
        </Space>
      </div>
      <Table rowKey="id" dataSource={items} columns={columns as any} pagination={false} />
      <Modal title={`新建${title}`} open={open} onOk={handleCreate} confirmLoading={submitting} onCancel={() => setOpen(false)}>
        <Form form={form} layout="vertical" initialValues={initialValues}>
          <Space direction="vertical" style={{ width: '100%' }}>
            {renderCreateForm(endpoint)}
          </Space>
        </Form>
      </Modal>
    </Card>
  )
}
