import { Layout, Menu } from 'antd'
import { Link, Route, Routes, useLocation } from 'react-router-dom'

import AIInfraGuardPage from './components/ai-infra-guard/AIInfraGuardPage'
import { DashboardPage } from './pages/DashboardPage'
import { ListPage } from './pages/ListPage'
import { ReportDetailPage } from './pages/ReportDetailPage'
import { RunDetailPage } from './pages/RunDetailPage'

const { Header, Sider, Content } = Layout

const items = [
  { key: '/', label: <Link to="/">AI Infra Guard</Link> },
  { key: '/dashboard', label: <Link to="/dashboard">仪表盘</Link> },
  { key: '/projects', label: <Link to="/projects">项目</Link> },
  { key: '/assets', label: <Link to="/assets">资产</Link> },
  { key: '/datasets', label: <Link to="/datasets">数据集</Link> },
  { key: '/benchmarks', label: <Link to="/benchmarks">Benchmark</Link> },
  { key: '/plans', label: <Link to="/plans">测试计划</Link> },
  { key: '/runs', label: <Link to="/runs">测试运行</Link> },
  { key: '/findings', label: <Link to="/findings">Findings</Link> },
  { key: '/reports', label: <Link to="/reports">报告</Link> },
]

export default function App() {
  const location = useLocation()
  const selectedKey = items.find((item) => location.pathname === item.key || (item.key !== '/' && location.pathname.startsWith(item.key)))?.key ?? '/'

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider>
        <div style={{ color: '#fff', padding: 16, fontWeight: 700 }}>AI Infra Guard</div>
        <Menu theme="dark" mode="inline" selectedKeys={[selectedKey]} items={items} />
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', paddingInline: 16, fontWeight: 600 }}>AI 安全扫描平台</Header>
        <Content style={{ margin: 16 }}>
          <Routes>
            <Route path="/" element={<AIInfraGuardPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/projects" element={<ListPage title="项目管理" endpoint="/projects" />} />
            <Route path="/assets" element={<ListPage title="资产管理" endpoint="/assets" />} />
            <Route path="/datasets" element={<ListPage title="数据集管理" endpoint="/datasets" />} />
            <Route path="/benchmarks" element={<ListPage title="Benchmark管理" endpoint="/benchmarks" />} />
            <Route path="/plans" element={<ListPage title="测试计划" endpoint="/test-plans" />} />
            <Route path="/runs" element={<ListPage title="测试运行" endpoint="/runs" />} />
            <Route path="/findings" element={<ListPage title="Findings" endpoint="/findings" />} />
            <Route path="/reports" element={<ListPage title="报告中心" endpoint="/reports" />} />
            <Route path="/runs/:id" element={<RunDetailPage />} />
            <Route path="/reports/:id" element={<ReportDetailPage />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  )
}
