# AI情感伴侣 - 部署文档

## 项目概述

AI情感伴侣是一个具有记忆管理、情感理解、性格生成能力的AI机器人。她能够通过您赋予的生活经历生成性格，理解人类情感，并结合记忆进行回复。

## 核心功能

1. **AI记忆系统**：存储AI的生活经历，形成独特性格
2. **用户记忆系统**：自动记录用户的特点和分享的琐事
3. **情感理解**：深度理解用户情绪，给予恰当回应
4. **多平台接入**：支持微信、抖音等主流平台

## 快速开始

### 环境要求

- Python 3.8+
- 依赖包见 `requirements.txt`

### 安装依赖

```bash
pip install -r requirements.txt
```

### 初始化AI记忆

在启动应用前，需要为AI添加生活经历记忆，形成她的性格：

```python
from src.agents.agent import add_ai_memory

# 添加童年记忆
add_ai_memory("小时候我总是喜欢一个人坐在窗边看下雨...", "童年")

# 添加少年记忆
add_ai_memory("中学时我经历过一段很孤独的时光...", "少年")

# 添加青年记忆
add_ai_memory("在大学的时候，我曾经因为迷茫而陷入抑郁状态...", "青年")

# 添加成年记忆
add_ai_memory("工作后我学会了在压力下保持冷静...", "成年")
```

### 启动应用

```bash
python src/main.py
```

## 部署到云端服务器

### 方案一：Docker部署（推荐）

#### 1. 创建Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "src/main.py"]
```

#### 2. 构建镜像

```bash
docker build -t ai-companion .
```

#### 3. 运行容器

```bash
docker run -d -p 8000:8000 \
  -e COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key \
  -e COZE_INTEGRATION_MODEL_BASE_URL=your_base_url \
  --name ai-companion ai-companion
```

### 方案二：云服务器直接部署

#### 1. 连接服务器

```bash
ssh user@your-server-ip
```

#### 2. 安装依赖

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
sudo apt install python3 python3-pip -y

# 安装依赖
pip3 install -r requirements.txt
```

#### 3. 配置环境变量

编辑 `.bashrc` 或创建 `.env` 文件：

```bash
export COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key
export COZE_INTEGRATION_MODEL_BASE_URL=your_base_url
export COZE_WORKSPACE_PATH=/path/to/project
```

#### 4. 使用PM2守护进程

```bash
# 安装PM2
npm install -g pm2

# 启动应用
pm2 start python --name ai-companion -- src/main.py

# 查看日志
pm2 logs ai-companion

# 设置开机自启
pm2 startup
pm2 save
```

### 方案三：使用云服务（阿里云/腾讯云）

#### 使用云函数（Serverless）

1. 在云服务商平台创建函数
2. 上传代码包
3. 配置环境变量
4. 配置API网关触发器

#### 使用容器服务

1. 推送镜像到容器镜像仓库
2. 在容器服务中创建集群
3. 部署服务并配置负载均衡

## 安全建议

1. **API密钥保护**：
   - 永远不要将API密钥提交到Git
   - 使用环境变量或密钥管理服务
   - 定期轮换密钥

2. **数据安全**：
   - 用户记忆数据需加密存储
   - 遵守数据隐私法规（GDPR、个人信息保护法）
   - 提供用户记忆删除功能

3. **访问控制**：
   - 限制后端管理接口的访问权限
   - 使用JWT或API Key认证
   - 定期审查访问日志

## 性能优化

1. **知识库优化**：
   - 合理设置分块大小（chunk_config）
   - 定期清理过期记忆
   - 使用缓存加速检索

2. **对话优化**：
   - 控制短期记忆窗口大小
   - 使用流式响应提升用户体验
   - 实现请求限流

3. **资源优化**：
   - 使用CDN加速静态资源
   - 配置负载均衡
   - 监控资源使用情况

## 监控与日志

### 日志配置

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/work/logs/bypass/app.log'),
        logging.StreamHandler()
    ]
)
```

### 监控指标

- API响应时间
- 对话成功率
- 用户记忆增长量
- 错误率
- 资源使用率（CPU/内存）

## 备份与恢复

### 数据备份

```bash
# 备份知识库数据
coze-coding-ai knowledge export --output backup.json

# 定时备份
0 2 * * * /path/to/backup_script.sh
```

### 数据恢复

```bash
# 恢复知识库数据
coze-coding-ai knowledge import --input backup.json
```

## 故障排查

### 常见问题

1. **知识库连接失败**
   - 检查网络连接
   - 验证API密钥
   - 查看日志错误信息

2. **Agent响应超时**
   - 增加 `timeout` 配置
   - 检查模型服务状态
   - 优化提示词长度

3. **记忆检索不相关**
   - 调整 `min_score` 阈值
   - 优化记忆内容质量
   - 调整 `top_k` 参数

## 更新与维护

### 版本更新

```bash
# 拉取最新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启服务
pm2 restart ai-companion
```

### 日常维护

- 定期清理无效记忆
- 更新AI生活经历
- 监控系统性能
- 优化Prompt和工具配置

## 技术支持

如有问题，请查看：
- 项目README
- API文档
- GitHub Issues
