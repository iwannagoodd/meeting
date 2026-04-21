# 无纸化会议助手

基于 LangGraph 的多 Agent 协同系统，实现会议全流程智能辅助。

## 功能特性

### 会前准备
- 📄 自动解析会议文档（支持 .txt, .md, .docx, .pdf）
- 🧠 提取会议信息（时间、地点、人员、议程）
- 📱 生成标准 JSON 格式通知短信
- 📚 构建知识库

### 会中支持
- 📝 实时会议笔记记录
- ✅ 自动提取待办事项
- 🎯 标记关键决策点

### 会后总结
- 📊 生成会议纪要
- 📋 创建追踪任务
- 💾 持久化记忆存储

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
ANTHROPIC_API_KEY=your_api_key_here
```

### 3. 运行应用

```bash
chainlit run app.py -w
```

访问 http://localhost:8000 开始使用。

### 4. 测试

```bash
python tests/test_agents.py
```

## 项目结构

```
D:\Agent\AIassitan\
├── app.py                      # Chainlit UI 入口
├── config.py                   # 全局配置
├── requirements.txt            # 依赖
│
├── agents/                     # Agent 定义
│   ├── base.py                 # 基础 Agent 类
│   ├── knowledge.py            # 知识库 Agent
│   ├── pre_meeting.py          # 会前 Agent
│   ├── notification.py         # 通知 Agent
│   ├── in_meeting.py           # 会中 Agent
│   └── post_meeting.py         # 会后 Agent
│
├── graph/                      # LangGraph 编排
│   ├── state.py                # 共享状态定义
│   └── workflow.py             # 工作流图
│
├── skills/                     # MCP Skills
│   ├── document_parser.py      # 文档解析
│   ├── json_formatter.py       # JSON 格式化
│   ├── sms_generator.py        # 短信生成
│   └── summary_generator.py    # 总结生成
│
├── mcp_server/                 # MCP Server
│   └── server.py               # MCP 服务
│
├── memory/                     # 记忆存储
│   ├── store.py                # SQLite 存储
│   └── models.py               # 数据模型
│
└── storage/                    # 文件存储
    ├── uploads/                # 上传文件
    └── output/                 # 生成输出
```

## 可用命令

在聊天界面中使用以下命令：

- `/info` - 查看会议信息
- `/notify` - 生成会议通知
- `/notes` - 查看会议笔记
- `/summary` - 查看会议纪要
- `/help` - 显示帮助

## MCP 工具

运行 MCP 服务器：

```bash
python mcp_server/server.py
```

可用工具：
- `parse_document` - 解析文档
- `format_json` - 格式化 JSON
- `generate_sms_notification` - 生成通知短信
- `extract_meeting_info` - 提取会议信息
- `generate_summary` - 生成总结

## 开发计划

- [ ] 集成真实 LLM 调用（目前为简化版）
- [ ] 添加语音转文字功能
- [ ] 完善记忆检索机制
- [ ] 添加用户认证
- [ ] 支持更多文档格式

## 技术栈

| 组件 | 选型 |
|------|------|
| Agent 框架 | LangGraph |
| UI 框架 | Chainlit |
| 模型 | Claude API / 任意 LLM |
| 记忆存储 | SQLite |
| MCP | FastMCP |

## Agent 架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    Meeting Graph                            │
│                                                             │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐ │
│   │  PreMeeting  │───▶│  InMeeting   │───▶│ PostMeeting  │ │
│   │    Agent     │    │    Agent     │    │    Agent     │ │
│   └──────┬───────┘    └──────┬───────┘    └──────┬───────┘ │
│          │                   │                   │         │
│          ▼                   ▼                   ▼         │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐ │
│   │  Knowledge   │    │  Realtime    │    │  Summary     │ │
│   │   Agent      │    │  Note Agent  │    │  Agent       │ │
│   └──────────────┘    └──────────────┘    └──────────────┘ │
│                                                             │
│   ┌──────────────┐                                          │
│   │ Notification │◀─────────────────────────────────────┐  │
│   │   Agent      │                                       │  │
│   └──────────────┘                                       │  │
│         ▲                                                │  │
│         └────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```
