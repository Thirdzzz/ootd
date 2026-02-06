这是 OOTD 管理工具的 **模块一：全局视图 (prd_overview.md)**。

作为项目的总纲，本模块旨在定义系统的顶层架构、技术选型以及各功能模块间的逻辑依赖，确保后续开发不偏离核心目标。

---

# PRD 01: 全局视图 (Overview)

**项目名称**：OOTD Private Manager (Wife Edition)  
**产品定义**：基于 Python 的轻量化私人衣橱数字化方案  
**核心目标**：消除衣柜信息差，实现“1分钟完成周末穿搭决策”

---

## 1. 顶层逻辑框架 (High-Level Architecture)

系统采用 **Serverless 架构** 思想，利用 Python 生态实现快速交付，通过 Supabase 解决多端同步的痛点。

```mermaid
graph TD
    User((用户/老婆)) <--> UI[Streamlit Frontend]
    
    subgraph "Logic Layer (Python)"
        UI <--> Auth[Auth Module]
        UI <--> Core[Business Logic Module]
        Core <--> Analytics[Analysis Engine]
    end
    
    subgraph "Data Layer (Supabase)"
        Auth <--> S_Auth[Supabase Auth]
        Core <--> DB[(PostgreSQL)]
        Core <--> Storage[(Image Bucket)]
    end
```

---

## 2. 模块划分与依赖关系

项目拆分为四个核心模块，通过 `User_ID` 实现全局数据隔离：

1.  **Auth (鉴权模块)**: 
    *   **职责**: 处理登录/登出，提供会话状态。
    *   **依赖**: 被所有其他模块依赖。
2.  **Database (数据架构)**: 
    *   **职责**: 定义单品、组合、日历的表结构及存储桶规则。
    *   **依赖**: 无。
3.  **Core (核心业务)**: 
    *   **职责**: 实现单品增删改查、穿搭逻辑组装、日历记录。
    *   **依赖**: Auth, Database。
4.  **Analytics (统计分析)**: 
    *   **职责**: 计算 CPW (单次穿着成本)、分析使用频次。
    *   **依赖**: Core。

---

## 3. 技术栈选型 (Technology Stack)

| 维度 | 选型 | 决策逻辑 |
| :--- | :--- | :--- |
| **语言** | Python 3.10 | 开发效率最高，方便后续接入 AI 图像处理库。 |
| **框架** | Streamlit | **核心理由**：无需写 HTML/CSS 即可生成适配手机端的 Web 应用，适合快速交付。 |
| **后端/DB** | Supabase | **核心理由**：集成 Postgres + Auth + Object Storage。省去自建服务器和维护数据库的成本。 |
| **部署** | Streamlit Cloud / Vercel | 零成本部署，支持 GitHub 联动持续集成 (CI/CD)。 |

---

## 4. 全局约束与原则

### 4.1 交互原则 (UX Principles)
*   **Mobile-First**: 必须在手机浏览器上完美操作（按钮间距大于 44px）。
*   **Minimal Typing**: 尽量使用下拉框 (Select) 和点击 (Click)，减少文字输入。
*   **Visual First**: 列表页必须以图片为核心，文字仅作为辅助标签。

### 4.2 数据约束
*   **图片压缩**: 上传前需在客户端或服务端进行等比例压缩（建议宽度不超 1080px），以节省云存储空间并提升加载速度。
*   **时区处理**: 穿搭日历统一使用 `Asia/Shanghai` 偏移量，避免跨设备显示的日期误差。

### 4.3 安全约束
*   **隔离原则**: 数据库开启 RLS (Row Level Security)，确保用户 A 无法通过 API 看到用户 B 的图片。

---

## 5. 演进路线图 (Roadmap)

*   **Phase 1 (MVP)**: 完成 `Auth` + `Database` 搭建，实现基础拍照录入与日历打卡。
*   **Phase 2 (Optimization)**: 优化 `Core` 模块，加入图片自动去背景 (rembg) 与多维筛选。
*   **Phase 3 (Intelligence)**: 接入天气 API，实现 `Analytics` 模块的智能穿搭建议。
