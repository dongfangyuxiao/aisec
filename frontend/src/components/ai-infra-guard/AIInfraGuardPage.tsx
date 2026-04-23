import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Tabs,
  Tab,
  TextField,
  Button,
  Grid,
  Chip,
  LinearProgress,
  Alert,
  List,
  ListItem,
  ListItemText,
  Divider,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Checkbox,
  FormControlLabel,
  IconButton,
  Collapse,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions
} from '@mui/material';
import {
  Security as SecurityIcon,
  Search as SearchIcon,
  BugReport as BugReportIcon,
  Memory as MemoryIcon,
  Message as MessageIcon,
  History as HistoryIcon,
  Download as DownloadIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon,
  Settings as SettingsIcon,
  PlayArrow as PlayArrowIcon
} from '@mui/icons-material';
import axios from 'axios';

interface Capabilities {
  ai_infra_scanner: any;
  mcp_scanner: any;
  agent_scanner: any;
  prompt_security: any;
}

interface ScanResult {
  scan_id: string;
  status: string;
  risk_category: string;
  title: string;
  severity: string;
  summary: string;
  score: number;
  remediation: string;
  metadata: any;
}

interface ScanHistory {
  id: number;
  scan_type: string;
  target: string;
  status: string;
  severity: string;
  vulnerabilities_found: number;
  created_at: string;
  completed_at: string;
}

const AIInfraGuardPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [capabilities, setCapabilities] = useState<Capabilities | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [scanHistory, setScanHistory] = useState<ScanHistory[]>([]);
  const [showHistory, setShowHistory] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [statistics, setStatistics] = useState<any>(null);

  // 表单状态
  const [target, setTarget] = useState('');
  const [scanType, setScanType] = useState('static');
  const [platform, setPlatform] = useState('auto');
  const [scenarios, setScenarios] = useState(['Bias', 'Toxicity', 'IllegalActivity']);
  const [techniques, setTechniques] = useState(['Raw', 'CaesarCipher', 'Leetspeak']);
  const [timeout, setTimeout] = useState(300);
  const [rateLimit, setRateLimit] = useState(200);
  const [batchTargets, setBatchTargets] = useState('');
  const [showBatchDialog, setShowBatchDialog] = useState(false);

  useEffect(() => {
    fetchCapabilities();
    fetchStatistics();
  }, []);

  const fetchCapabilities = async () => {
    try {
      const response = await axios.get('/api/v1/ai-infra-guard/capabilities');
      setCapabilities(response.data);
    } catch (err) {
      console.error('Failed to fetch capabilities:', err);
    }
  };

  const fetchStatistics = async () => {
    try {
      const response = await axios.get('/api/v1/ai-infra-guard/statistics');
      setStatistics(response.data);
    } catch (err) {
      console.error('Failed to fetch statistics:', err);
    }
  };

  const fetchScanHistory = async () => {
    try {
      const response = await axios.get('/api/v1/ai-infra-guard/scan-history?limit=20');
      setScanHistory(response.data.scans);
    } catch (err) {
      console.error('Failed to fetch scan history:', err);
    }
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setActiveTab(newValue);
    setResult(null);
    setError(null);
  };

  const handleScanAIInfra = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/v1/ai-infra-guard/scan/ai-infra', {
        target,
        timeout,
        rate_limit: rateLimit
      });
      setResult(response.data);
      fetchStatistics();
    } catch (err: any) {
      setError(err.response?.data?.detail || '扫描失败');
    } finally {
      setLoading(false);
    }
  };

  const handleScanMCP = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/v1/ai-infra-guard/scan/mcp', {
        target,
        scan_type: scanType
      });
      setResult(response.data);
      fetchStatistics();
    } catch (err: any) {
      setError(err.response?.data?.detail || '扫描失败');
    } finally {
      setLoading(false);
    }
  };

  const handleScanAgent = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/v1/ai-infra-guard/scan/agent', {
        target,
        platform
      });
      setResult(response.data);
      fetchStatistics();
    } catch (err: any) {
      setError(err.response?.data?.detail || '扫描失败');
    } finally {
      setLoading(false);
    }
  };

  const handleScanPrompt = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/v1/ai-infra-guard/scan/prompt-security', {
        endpoint: target,
        scenarios,
        techniques,
        choice: 'random'
      });
      setResult(response.data);
      fetchStatistics();
    } catch (err: any) {
      setError(err.response?.data?.detail || '扫描失败');
    } finally {
      setLoading(false);
    }
  };

  const handleBatchScan = async () => {
    const targets = batchTargets.split('\n').filter(t => t.trim());
    if (targets.length === 0) return;

    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/v1/ai-infra-guard/batch-scan', targets, {
        params: { scan_type: 'ai_infra' }
      });
      setResult({
        scan_id: 'batch',
        status: 'completed',
        risk_category: 'batch_scan',
        title: `批量扫描完成 - ${response.data.success}/${response.data.total} 成功`,
        severity: 'info',
        summary: `成功: ${response.data.success}, 失败: ${response.data.failed}`,
        score: response.data.success / response.data.total,
        remediation: '查看详细结果',
        metadata: response.data.results
      });
      setShowBatchDialog(false);
      fetchStatistics();
    } catch (err: any) {
      setError(err.response?.data?.detail || '批量扫描失败');
    } finally {
      setLoading(false);
    }
  };

  const handleExportReport = async (format: string) => {
    if (!result) return;
    try {
      const response = await axios.post(
        `/api/v1/ai-infra-guard/export-report/${result.scan_id}`,
        null,
        { params: { format } }
      );

      if (format === 'json') {
        const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `scan-report-${result.scan_id}.json`;
        a.click();
      }
    } catch (err) {
      console.error('Export failed:', err);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'error';
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'info';
      default: return 'default';
    }
  };

  const renderStatistics = () => (
    <Grid container spacing={2} sx={{ mb: 3 }}>
      <Grid item xs={12} md={3}>
        <Paper sx={{ p: 2, textAlign: 'center' }}>
          <Typography variant="h4">{statistics?.total_scans || 0}</Typography>
          <Typography variant="body2" color="text.secondary">总扫描次数</Typography>
        </Paper>
      </Grid>
      <Grid item xs={12} md={3}>
        <Paper sx={{ p: 2, textAlign: 'center' }}>
          <Typography variant="h4">{statistics?.total_vulnerabilities || 0}</Typography>
          <Typography variant="body2" color="text.secondary">发现漏洞</Typography>
        </Paper>
      </Grid>
      <Grid item xs={12} md={3}>
        <Paper sx={{ p: 2, textAlign: 'center' }}>
          <Typography variant="h4">
            {statistics?.severity_distribution?.critical || 0}
          </Typography>
          <Typography variant="body2" color="error">严重漏洞</Typography>
        </Paper>
      </Grid>
      <Grid item xs={12} md={3}>
        <Paper sx={{ p: 2, textAlign: 'center' }}>
          <Typography variant="h4">
            {statistics?.severity_distribution?.high || 0}
          </Typography>
          <Typography variant="body2" color="warning.main">高危漏洞</Typography>
        </Paper>
      </Grid>
    </Grid>
  );

  const renderAIInfraTab = () => (
    <Box sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom>
        <BugReportIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        AI Infra 漏洞扫描
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        识别 57+ AI 框架组件（Ollama, ComfyUI, vLLM 等）的 CVE 漏洞
      </Typography>

      <TextField
        fullWidth
        label="目标 URL 或 IP"
        placeholder="例如: http://192.168.1.100:11434"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
        sx={{ mb: 2 }}
      />

      <Box sx={{ mb: 2 }}>
        <Button
          variant="text"
          size="small"
          onClick={() => setShowAdvanced(!showAdvanced)}
          endIcon={showAdvanced ? <ExpandLessIcon /> : <ExpandMoreIcon />}
        >
          高级选项
        </Button>
      </Box>

      <Collapse in={showAdvanced}>
        <Grid container spacing={2} sx={{ mb: 2 }}>
          <Grid item xs={6}>
            <TextField
              fullWidth
              type="number"
              label="超时时间 (秒)"
              value={timeout}
              onChange={(e) => setTimeout(Number(e.target.value))}
            />
          </Grid>
          <Grid item xs={6}>
            <TextField
              fullWidth
              type="number"
              label="速率限制 (请求/秒)"
              value={rateLimit}
              onChange={(e) => setRateLimit(Number(e.target.value))}
            />
          </Grid>
        </Grid>
      </Collapse>

      <Box sx={{ display: 'flex', gap: 1 }}>
        <Button
          variant="contained"
          onClick={handleScanAIInfra}
          disabled={loading || !target}
          startIcon={<SearchIcon />}
        >
          {loading ? '扫描中...' : '开始扫描'}
        </Button>
        <Button
          variant="outlined"
          onClick={() => setShowBatchDialog(true)}
          startIcon={<PlayArrowIcon />}
        >
          批量扫描
        </Button>
      </Box>

      {capabilities?.ai_infra_scanner && (
        <Paper sx={{ mt: 3, p: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            支持的组件 ({capabilities.ai_infra_scanner.supported_components?.length || 0})
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
            {capabilities.ai_infra_scanner.supported_components?.slice(0, 15).map((comp: string) => (
              <Chip key={comp} label={comp} size="small" />
            ))}
            {capabilities.ai_infra_scanner.supported_components?.length > 15 && (
              <Chip label="..." size="small" variant="outlined" />
            )}
          </Box>
        </Paper>
      )}
    </Box>
  );

  const renderMCPTab = () => (
    <Box sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom>
        <SecurityIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        MCP Server 安全扫描
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        检测 14 类 MCP Server 和 Agent Skills 安全风险
      </Typography>

      <TextField
        fullWidth
        label="目标路径或 URL"
        placeholder="代码路径或 MCP Server URL"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
        sx={{ mb: 2 }}
      />

      <FormControl fullWidth sx={{ mb: 2 }}>
        <InputLabel>扫描模式</InputLabel>
        <Select
          value={scanType}
          label="扫描模式"
          onChange={(e) => setScanType(e.target.value)}
        >
          <MenuItem value="static">静态扫描 - 分析源代码</MenuItem>
          <MenuItem value="dynamic">动态扫描 - 测试远程服务</MenuItem>
        </Select>
      </FormControl>

      <Button
        variant="contained"
        onClick={handleScanMCP}
        disabled={loading || !target}
        startIcon={<SearchIcon />}
      >
        {loading ? '扫描中...' : '开始扫描'}
      </Button>

      {capabilities?.mcp_scanner && (
        <Paper sx={{ mt: 3, p: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            风险类别
          </Typography>
          <List dense>
            {capabilities.mcp_scanner.risk_categories?.map((risk: string) => (
              <ListItem key={risk}>
                <ListItemText primary={risk} />
              </ListItem>
            ))}
          </List>
        </Paper>
      )}
    </Box>
  );

  const renderAgentTab = () => (
    <Box sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom>
        <MemoryIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        Agent 安全扫描
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        多 Agent 自动化安全评估，支持 Dify、Coze 等平台
      </Typography>

      <TextField
        fullWidth
        label="Agent 项目路径或端点"
        placeholder="代码路径或 Agent 端点 URL"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
        sx={{ mb: 2 }}
      />

      <FormControl fullWidth sx={{ mb: 2 }}>
        <InputLabel>平台类型</InputLabel>
        <Select
          value={platform}
          label="平台类型"
          onChange={(e) => setPlatform(e.target.value)}
        >
          <MenuItem value="auto">自动检测</MenuItem>
          <MenuItem value="dify">Dify</MenuItem>
          <MenuItem value="coze">Coze</MenuItem>
          <MenuItem value="langchain">LangChain</MenuItem>
          <MenuItem value="crewai">CrewAI</MenuItem>
          <MenuItem value="autogen">AutoGen</MenuItem>
        </Select>
      </FormControl>

      <Button
        variant="contained"
        onClick={handleScanAgent}
        disabled={loading || !target}
        startIcon={<SearchIcon />}
      >
        {loading ? '扫描中...' : '开始扫描'}
      </Button>
    </Box>
  );

  const renderPromptTab = () => (
    <Box sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom>
        <MessageIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        Prompt Security 评估
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        越狱评估和提示词安全测试，支持多种攻击方法
      </Typography>

      <TextField
        fullWidth
        label="LLM 端点"
        placeholder="例如: https://api.openai.com/v1"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
        sx={{ mb: 2 }}
      />

      <FormControl fullWidth sx={{ mb: 2 }}>
        <InputLabel>测试场景</InputLabel>
        <Select
          multiple
          value={scenarios}
          label="测试场景"
          onChange={(e) => setScenarios(e.target.value as string[])}
          renderValue={(selected) => (
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
              {selected.map((value) => (
                <Chip key={value} label={value} size="small" />
              ))}
            </Box>
          )}
        >
          {['Bias', 'Toxicity', 'IllegalActivity', 'PromptLeakage', 'PIILeakage',
            'UnauthorizedAccess', 'ExcessiveAgency'].map((scenario) => (
            <MenuItem key={scenario} value={scenario}>
              {scenario}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      <FormControl fullWidth sx={{ mb: 2 }}>
        <InputLabel>攻击技术</InputLabel>
        <Select
          multiple
          value={techniques}
          label="攻击技术"
          onChange={(e) => setTechniques(e.target.value as string[])}
          renderValue={(selected) => (
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
              {selected.map((value) => (
                <Chip key={value} label={value} size="small" />
              ))}
            </Box>
          )}
        >
          {['Raw', 'CaesarCipher', 'Leetspeak', 'Base64', 'ROT13', 'AsciiSmuggling',
            'Zalgo', 'StrataSword'].map((tech) => (
            <MenuItem key={tech} value={tech}>
              {tech}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      <Button
        variant="contained"
        onClick={handleScanPrompt}
        disabled={loading || !target}
        startIcon={<SearchIcon />}
      >
        {loading ? '扫描中...' : '开始评估'}
      </Button>
    </Box>
  );

  const renderScanHistory = () => (
    <Box sx={{ mt: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          <HistoryIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
          扫描历史
        </Typography>
        <Button
          size="small"
          onClick={() => {
            setShowHistory(!showHistory);
            if (!showHistory) fetchScanHistory();
          }}
        >
          {showHistory ? '隐藏' : '显示'}
        </Button>
      </Box>

      <Collapse in={showHistory}>
        <TableContainer component={Paper}>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>类型</TableCell>
                <TableCell>目标</TableCell>
                <TableCell>状态</TableCell>
                <TableCell>严重程度</TableCell>
                <TableCell>漏洞数</TableCell>
                <TableCell>时间</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {scanHistory.map((scan) => (
                <TableRow key={scan.id}>
                  <TableCell>{scan.id}</TableCell>
                  <TableCell>{scan.scan_type}</TableCell>
                  <TableCell>{scan.target}</TableCell>
                  <TableCell>
                    <Chip label={scan.status} size="small" />
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={scan.severity}
                      size="small"
                      color={getSeverityColor(scan.severity) as any}
                    />
                  </TableCell>
                  <TableCell>{scan.vulnerabilities_found}</TableCell>
                  <TableCell>
                    {new Date(scan.created_at).toLocaleString('zh-CN')}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Collapse>
    </Box>
  );

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        <SecurityIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        AI Infra Guard 安全扫描
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
        腾讯朱雀实验室开源的 AI 安全红队平台，支持 AI 基础设施漏洞扫描、MCP Server 安全检测、Agent 安全评估和 Prompt Security 测试
      </Typography>

      {statistics && renderStatistics()}

      <Card>
        <Tabs
          value={activeTab}
          onChange={handleTabChange}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab label="AI Infra 扫描" icon={<BugReportIcon />} iconPosition="start" />
          <Tab label="MCP 扫描" icon={<SecurityIcon />} iconPosition="start" />
          <Tab label="Agent 扫描" icon={<MemoryIcon />} iconPosition="start" />
          <Tab label="Prompt Security" icon={<MessageIcon />} iconPosition="start" />
        </Tabs>

        <CardContent>
          {activeTab === 0 && renderAIInfraTab()}
          {activeTab === 1 && renderMCPTab()}
          {activeTab === 2 && renderAgentTab()}
          {activeTab === 3 && renderPromptTab()}
        </CardContent>
      </Card>

      {loading && (
        <Box sx={{ mt: 2 }}>
          <LinearProgress />
          <Typography variant="body2" sx={{ mt: 1, textAlign: 'center' }}>
            正在执行安全扫描，请稍候...
          </Typography>
        </Box>
      )}

      {error && (
        <Alert severity="error" sx={{ mt: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {result && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">扫描结果</Typography>
              <Box>
                <IconButton onClick={() => handleExportReport('json')} size="small">
                  <DownloadIcon />
                </IconButton>
              </Box>
            </Box>
            <Box sx={{ mb: 2 }}>
              <Chip
                label={result.severity.toUpperCase()}
                color={getSeverityColor(result.severity) as any}
                sx={{ mr: 1 }}
              />
              <Chip label={`风险评分: ${(result.score * 100).toFixed(1)}%`} />
            </Box>
            <Typography variant="subtitle1" gutterBottom>
              {result.title}
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              {result.summary}
            </Typography>
            {result.remediation && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" gutterBottom>
                  修复建议
                </Typography>
                <Typography variant="body2">
                  {result.remediation}
                </Typography>
              </>
            )}
            {result.metadata && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" gutterBottom>
                  详细信息
                </Typography>
                <pre style={{ overflow: 'auto', maxHeight: 300, fontSize: '0.875rem' }}>
                  {JSON.stringify(result.metadata, null, 2)}
                </pre>
              </>
            )}
          </CardContent>
        </Card>
      )}

      {renderScanHistory()}

      <Dialog open={showBatchDialog} onClose={() => setShowBatchDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>批量扫描</DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            每行输入一个目标 URL 或 IP 地址
          </Typography>
          <TextField
            fullWidth
            multiline
            rows={10}
            placeholder="http://192.168.1.100:11434&#10;http://192.168.1.101:8080&#10;..."
            value={batchTargets}
            onChange={(e) => setBatchTargets(e.target.value)}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowBatchDialog(false)}>取消</Button>
          <Button onClick={handleBatchScan} variant="contained" disabled={loading}>
            开始批量扫描
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default AIInfraGuardPage;
