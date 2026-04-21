# 快速上手指南

## 1. 环境准备

### 安装 Python
确保已安装 Python 3.10 或更高版本：
```bash
python --version
```

### 创建虚拟环境（推荐）
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

### 安装依赖
```bash
pip install -r requirements.txt
```

## 2. 配置 API 密钥

复制环境变量示例文件：
```bash
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

编辑 `.env` 文件，填入你的 API 密钥：
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

## 3. 运行测试

### 运行 Demo
```bash
python demo.py
```

### 运行测试套件
```bash
python tests/test_agents.py
```

## 4. 启动应用

### 使用启动脚本（Windows）
双击 `start.bat`

### 手动启动
```bash
chainlit run app.py -w
```

访问 http://localhost:8000

## 5. 使用指南

### 基本流程

1. **上传会议文档**
   - 点击聊天界面的回形针图标
   - 选择会议通知文档（支持 .txt, .md, .docx, .pdf）
   - 系统会自动提取会议信息

2. **查看提取结果**
   - 输入 `/info` 查看提取的会议信息
   - 检查时间、地点、人员、议程是否正确

3. **生成通知**
   - 输入 `/notify` 生成会议通知短信
   - 输出为标准 JSON 格式，可直接调用短信 API

4. **会中记录**
   - 直接输入会议内容，系统会自动记录
   - 待办事项会自动提取并标记

5. **会后总结**
   - 输入 `/summary` 查看会议纪要

### 可用命令

| 命令 | 说明 |
|------|------|
| `/info` | 查看会议信息 |
| `/notify` | 生成会议通知 |
| `/notes` | 查看会议笔记 |
| `/summary` | 查看会议纪要 |
| `/help` | 显示帮助 |

## 6. 示例文档

创建一个会议文档 `meeting.txt`：

```
2026 年度产品规划会议

时间：2026 年 5 月 10 日 上午 9:00-11:30
地点：公司总部 12 楼多功能厅

参会人员：张三，李四，王五，赵六

议程：
1. 2025 年产品回顾
2. 市场竞争分析
3. 2026 年产品路线图
4. 资源需求讨论
```

上传后系统会自动提取：
- 会议主题：2026 年度产品规划会议
- 时间：2026 年 5 月 10 日 上午 9:00-11:30
- 地点：公司总部 12 楼多功能厅
- 人员：张三、李四、王五、赵六
- 议程：4 个项目

## 7. 故障排除

### 问题：无法启动应用
**解决**：检查 Python 版本，确保 >= 3.10

### 问题：导入错误
**解决**：确保在虚拟环境中，重新运行 `pip install -r requirements.txt`

### 问题：端口被占用
**解决**：修改 `.env` 中的 `CHAINLIT_PORT` 为其他端口

### 问题：文档解析失败
**解决**：检查文件格式是否支持，或转换为 .txt 格式

## 8. 下一步

- 尝试上传不同类型的会议文档
- 测试完整的会前 -> 会中 -> 会后流程
- 集成到现有的会议系统
- 根据需求定制 Agent 行为
