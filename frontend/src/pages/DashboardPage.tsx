import { useEffect, useState } from 'react'
import { Card, Col, Row, Statistic } from 'antd'

import { api } from '../services/api'

export function DashboardPage() {
  const [summary, setSummary] = useState({
    projectCount: 0,
    assetCount: 0,
    runCount: 0,
    highFindingCount: 0,
  })

  useEffect(() => {
    api.get('/dashboard/summary').then((res) => setSummary(res.data.data)).catch(() => undefined)
  }, [])

  return (
    <Row gutter={[16, 16]}>
      <Col span={6}><Card><Statistic title="项目数" value={summary.projectCount} /></Card></Col>
      <Col span={6}><Card><Statistic title="资产数" value={summary.assetCount} /></Card></Col>
      <Col span={6}><Card><Statistic title="运行数" value={summary.runCount} /></Card></Col>
      <Col span={6}><Card><Statistic title="高危Finding" value={summary.highFindingCount} /></Card></Col>
    </Row>
  )
}
