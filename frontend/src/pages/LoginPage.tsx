import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Card, Form, Input, message, Typography } from 'antd'
import { api } from '../services/api'

export function LoginPage() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)

  const handleLogin = async (values: { username: string; password: string }) => {
    setLoading(true)
    try {
      const res = await api.post('/auth/login', values)
      if (res.data.code === 0) {
        localStorage.setItem('token', res.data.data.access_token)
        localStorage.setItem('user', JSON.stringify(res.data.data.user))
        message.success('登录成功')
        navigate('/dashboard')
      } else {
        message.error(res.data.message || '登录失败')
      }
    } catch (err: any) {
      message.error(err.response?.data?.message || '登录失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ 
      height: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      background: '#f0f2f5'
    }}>
      <Card title="AI安全评估平台" style={{ width: 400 }}>
        <Typography.Paragraph style={{ textAlign: 'center', color: '#666' }}>
          请登录以继续
        </Typography.Paragraph>
        <Form onFinish={handleLogin}>
          <Form.Item 
            name="username" 
            rules={[{ required: true, message: '请输入用户名' }]}
          >
            <Input placeholder="用户名" />
          </Form.Item>
          <Form.Item 
            name="password" 
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password placeholder="密码" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              登录
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  )
}
