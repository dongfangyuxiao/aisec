import { useEffect, useState } from 'react'
import { Card, Table, Tag, Typography, Pagination } from 'antd'
import { api } from '../services/api'

interface AuditLog {
  id: number
  user_id: number
  action: string
  resource_type: string
  resource_id: number
  created_at: string
  ip_address: string
}

const ACTION_COLORS: Record<string, string> = {
  create: 'green',
  update: 'blue',
  delete: 'red',
  login: 'purple',
  approve: 'orange',
}

export function AuditLogPage() {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [pagination, setPagination] = useState({ page: 1, pageSize: 20, total: 0 })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    loadLogs()
  }, [pagination.page])

  const loadLogs = async () => {
    setLoading(true)
    try {
      const res = await api.get('/audit', {
        params: { page: pagination.page, page_size: pagination.pageSize }
      })
      setLogs(res.data.data?.items || [])
      setPagination(prev => ({ ...prev, total: res.data.data?.pagination?.total || 0 }))
    } catch (err) {
      console.error('Failed to load audit logs:', err)
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '用户ID', dataIndex: 'user_id', key: 'user_id', width: 100 },
    { 
      title: '操作', 
      dataIndex: 'action', 
      key: 'action',
      render: (v: string) => <Tag color={ACTION_COLORS[v] || 'default'}>{v}</Tag>
    },
    { title: '资源类型', dataIndex: 'resource_type', key: 'resource_type' },
    { title: '资源ID', dataIndex: 'resource_id', key: 'resource_id' },
    { 
      title: 'IP地址', 
      dataIndex: 'ip_address', 
      key: 'ip_address',
      render: (v: string) => v || '-'
    },
    { 
      title: '时间', 
      dataIndex: 'created_at', 
      key: 'created_at',
      render: (v: string) => v ? new Date(v).toLocaleString('zh-CN') : '-'
    },
  ]

  return (
    <Card title="审计日志">
      <Table
        rowKey="id"
        dataSource={logs}
        columns={columns}
        pagination={false}
        loading={loading}
        size="middle"
      />
      <div style={{ marginTop: 16, textAlign: 'right' }}>
        <Pagination
          current={pagination.page}
          pageSize={pagination.pageSize}
          total={pagination.total}
          onChange={(p) => setPagination(prev => ({ ...prev, page: p }))}
          showTotal={(t) => `共 ${t} 条`}
        />
      </div>
    </Card>
  )
}
