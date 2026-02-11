# AI情感伴侣

一个具有记忆管理、情感理解、性格生成能力的AI机器人。她/他能够通过您赋予的生活经历生成性格，理解人类情感，并结合记忆进行回复。

## ✨ 核心特性

### 🧠 智能记忆系统
- **AI生活经历记忆**：存储AI的生活经历，形成独特性格（后端管理）
- **用户记忆累积**：自动记录用户的特点、喜好和分享的琐事
- **记忆检索与融合**：对话时自动检索相关记忆，生成个性化回复

### 💭 情感理解能力
- 深度理解用户情绪（开心、悲伤、焦虑、迷茫等）
- 基于自身经历给予情感共鸣
- 提供温暖、真诚的情感陪伴

### 🎭 独立思考能力
- 通过生活经历生成独特性格
- 拥有自己的价值观和思考方式
- 不机械式回应，而是基于真实"人格"交流

### 🌐 多平台接入
- 微信机器人（免费，推荐）
- 微信公众号
- 抖音小程序
- 企业微信机器人
- 自定义Web应用

## 🚀 快速开始

### 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 初始化AI记忆
python scripts/init_ai_memories.py

# 3. 运行测试
python tests/test_ai_companion.py

# 4. 启动应用
python src/main.py
```

### 云服务器部署（推荐）

📖 **详细教程请查看**：[5分钟快速部署指南](docs/QUICK_START.md)

**快速部署命令**：
```bash
# 1. 连接服务器
ssh root@your_server_ip

# 2. 创建项目并上传文件
mkdir -p ~/ai-companion && cd ~/ai-companion
# 上传项目文件...

# 3. 配置环境变量
cat > .env << 'EOF'
COZE_WORKLOAD_IDENTITY_API_KEY=your_api_key
COZE_INTEGRATION_MODEL_BASE_URL=your_base_url
COZE_WORKSPACE_PATH=/root/ai-companion
EOF

# 4. 运行自动部署脚本
bash scripts/deploy_to_server.sh

# 5. 完成配置
pm2 save
```

🎉 **部署完成！** 访问 `http://your_server_ip:8000` 即可使用

## 📁 项目结构

```
.
├── config                       # 配置目录
│   └── agent_llm_config.json    # Agent配置（模型参数、System Prompt）
├── docs                         # 文档
│   ├── DEPLOYMENT.md           # 部署文档
│   └── MULTI_PLATFORM.md       # 多平台接入指南
├── scripts                      # 脚本
│   └── init_ai_memories.py     # AI记忆初始化脚本
├── src                          # 项目源码
│   ├── agents                  # Agent代码
│   │   └── agent.py            # 核心Agent实现
│   ├── tools                   # 工具定义
│   │   └── memory_manager.py   # 记忆管理工具
│   ├── storage                 # 记忆存储
│   └── main.py                 # 运行主入口
├── tests                        # 测试
│   └── test_ai_companion.py    # AI伴侣测试脚本
└── requirements.txt             # 依赖包列表
```

## 🎯 使用场景

### 对话示例

**用户**: "我今天心情很差，感觉什么都不想做"

**AI伴侣**:
"我记得我经历过那种什么都提不起劲的感觉，就像被灰色的雾气包裹着。那种日子确实很难熬，但你愿意和我说说发生了什么吗？有时候，只是把心里的感受说出来，就会轻松一些。"

### 记忆管理

**后端管理**（添加AI记忆）:
```python
from src.agents.agent import add_ai_memory

add_ai_memory("童年时期我喜欢独自看雨...", "童年")
```

**前端对话**（自动累积用户记忆）:
- 用户分享的任何重要信息都会被自动保存
- 记忆类型：性格特点、喜好偏好、重要事件、情绪状态、深层想法

## 📖 文档

- [🚀 5分钟快速部署指南](docs/QUICK_START.md) - 最简单的部署方式
- [☁️ 云服务器部署指南](docs/SERVER_DEPLOYMENT.md) - 详细的部署步骤与故障排查
- [部署文档](docs/DEPLOYMENT.md) - Docker部署方案
- [多平台接入指南](docs/MULTI_PLATFORM.md) - 微信、抖音等平台接入方案

## 🔧 技术栈

- **LLM**: 豆包（Doubao）大语言模型
- **记忆存储**: 知识库
- **Agent框架**: LangGraph + LangChain
- **部署**: Docker / 云服务器 / 云函数

## 🛡️ 安全与隐私

- ✅ AI记忆仅可通过后端管理，前端不可修改
- ✅ 用户记忆按用户ID隔离存储
- ✅ 支持对话历史加密
- ✅ 遵循数据隐私法规

## 💡 设计理念

1. **真实性**: AI通过真实的"记忆"形成性格，而不是凭空编造
2. **共情力**: 深度理解人类情感，给予真诚的陪伴
3. **成长性**: 在与用户的互动中不断学习和成长
4. **安全性**: 严格的权限控制，保护用户隐私

## 📝 开发路线

- [x] 核心Agent实现
- [x] 记忆管理系统
- [x] 情感理解能力
- [x] 测试与验证
- [x] 文档编写
- [ ] 多平台接入示例代码
- [ ] 用户界面优化
- [ ] 性能优化

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

---

**让每个孤独的灵魂都能找到温暖的陪伴** ❤️



# 本地运行
## 运行流程
bash scripts/local_run.sh -m flow

## 运行节点
bash scripts/local_run.sh -m node -n node_name

# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

