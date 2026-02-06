# OOTD Private Manager (Wife Edition)

基于 Python 的轻量化私人衣橱数字化方案，帮助您实现"1分钟完成周末穿搭决策"。

## 功能特性

- 📸 **单品管理**：快速拍照录入，自动压缩图片，云端存储
- ✨ **搭配组合**：可视化搭配实验室，创建和保存穿搭 Look
- 📅 **穿搭日历**：记录每日穿搭，支持未来预约
- 📊 **数据分析**：穿着频次统计、单次穿着成本（CPW）计算、冷宫提醒

## 技术栈

- **Frontend**: Streamlit (Python Web Framework)
- **Backend**: Supabase (PostgreSQL + Auth + Storage)
- **Language**: Python 3.10+
- **Image**: Pillow

## 快速开始

### 1. 环境准备

确保已安装 Python 3.10 或更高版本：

```bash
python --version
```

### 2. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填写您的 Supabase 配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入您的 Supabase 项目信息：

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key-here
```

### 4. 初始化数据库

在 Supabase Dashboard 中执行 `database/schema.sql` 文件来创建数据表和权限策略。

### 5. 启动应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开（默认地址：http://localhost:8501）

## 项目结构

```
ootd/
├── app.py                    # Streamlit 主入口
├── requirements.txt          # Python 依赖
├── .env.example             # 环境变量模板
├── README.md                # 项目说明
├── CLAUDE.md                # 开发规范
├── docs/                    # PRD 文档
├── database/
│   └── schema.sql          # 数据库结构定义
├── src/
│   ├── config.py           # Supabase 配置
│   ├── auth.py             # 鉴权模块
│   ├── models/             # 数据模型
│   ├── services/           # 业务逻辑层
│   └── utils/              # 工具函数
├── pages/                  # Streamlit 页面
│   ├── 1_closet.py
│   ├── 2_outfit_lab.py
│   └── 3_calendar.py
├── components/             # UI 组件
└── tests/                  # 测试文件
```

## 开发指南

请参考 [CLAUDE.md](./CLAUDE.md) 了解详细的开发规范和代码质量标准。

## 文档

详细的产品需求文档请查看 `docs/` 目录：

- [全局视图 (Overview)](./docs/prd_overview.md)
- [数据架构 (Database)](./docs/prd_database.md)
- [核心业务逻辑 (Core Logic)](./docs/prd_core.md)
- [交互与视觉规范 (UX/UI)](./docs/prd_ux_ui.md)

## 许可证

Private Use Only - 本项目为个人使用工具
