import { useEffect, useState } from 'react'
import { Card, Typography } from 'antd'
import { useParams } from 'react-router-dom'

import { api } from '../services/api'

export function ReportDetailPage() {
  const { id } = useParams()
  const [report, setReport] = useState<any>(null)

  useEffect(() => {
    if (!id) return
    api.get(`/reports/${id}`).then((res) => setReport(res.data.data)).catch(() => setReport(null))
  }, [id])

  return (
    <Card>
      <Typography.Title level={4}>报告详情</Typography.Title>
      <Typography.Paragraph><strong>ID:</strong> {report?.id ?? id}</Typography.Paragraph>
      <Typography.Paragraph><strong>类型:</strong> {report?.report_type ?? '-'}</Typography.Paragraph>
      <Typography.Paragraph><strong>格式:</strong> {report?.format ?? '-'}</Typography.Paragraph>
      <Typography.Title level={5}>内容</Typography.Title>
      <pre style={{ whiteSpace: 'pre-wrap' }}>{report?.content ?? '暂无内容'}</pre>
    </Card>
  )
}
