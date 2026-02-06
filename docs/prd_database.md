这是 OOTD 管理工具的 **模块二：数据架构 (prd_database.md)**。

在字节和 Google，我们非常看重数据的**原子性**与**扩展性**。这不仅决定了现在的开发速度，也决定了未来接入 AI 推荐或自动打标时，是否需要推倒重来。

---

# PRD 02: 数据架构 (Database Design)

**版本**: v1.0
**核心目标**: 构建结构化衣橱底层，支持高效查询、多维统计及未来 AI 扩展。

---

## 1. 实体关系模型 (ER Diagram)

系统核心由 **单品 (Items)**、**组合 (Outfits)** 和 **日志 (Logs)** 三大实体组成。

```mermaid
erDiagram
    USERS ||--o{ ITEMS : owns
    ITEMS ||--o{ OUTFIT_ITEMS : contains
    OUTFITS ||--o{ OUTFIT_ITEMS : includes
    OUTFITS ||--o{ LOGS : recorded_in
    
    ITEMS {
        uuid id PK
        uuid user_id FK
        string image_url
        string category
        string season
        float price
        int status
        datetime created_at
    }

    OUTFITS {
        uuid id PK
        uuid user_id FK
        string name
        int rating
        string note
        datetime created_at
    }

    OUTFIT_ITEMS {
        uuid id PK
        uuid outfit_id FK
        uuid item_id FK
    }

    LOGS {
        uuid id PK
        uuid user_id FK
        uuid outfit_id FK
        date log_date
    }
```

---

## 2. 数据表详述

### 2.1 Items (单品表)
*存储每一件衣服/配饰的元数据。*

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK, Default: uuid_generate_v4() | 唯一标识 |
| `user_id` | UUID | FK (auth.users.id) | 所属用户 |
| `image_path` | String | NOT NULL | Supabase Storage 中的相对路径 |
| `category` | Enum | NOT NULL | 上装/下装/连衣裙/鞋履/配饰/包袋 |
| `season` | Enum | NOT NULL | 春/夏/秋/冬/四季通用 |
| `price` | Decimal | Default: 0 | 购入价格（用于计算 CPW） |
| `status` | Int | Default: 1 | 1:在库, 2:洗涤中, 3:已清理(软删除) |
| `created_at` | Timestamp | Default: now() | 录入时间 |

### 2.2 Outfits (穿搭组合表)
*存储用户手动搭配好的“Look”。*

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 唯一标识 |
| `user_id` | UUID | FK | 所属用户 |
| `name` | String | | 组合名称（如：周六野餐风） |
| `rating` | Int | Range: 1-5 | 满意度打分 |
| `note` | Text | | 穿搭心得/评价 |

### 2.3 Outfit_Items (组合-单品关联表)
*中间表，处理单品与组合的多对多关系。*

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `outfit_id` | UUID | FK (Outfits.id) | 级联删除 |
| `item_id` | UUID | FK (Items.id) | 级联删除 |

### 2.4 Logs (穿搭日历记录表)
*记录哪一天穿了哪一套组合。*

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PK | 唯一标识 |
| `user_id` | UUID | FK | 所属用户 |
| `outfit_id` | UUID | FK (Outfits.id) | 穿着的组合 |
| `log_date` | Date | NOT NULL | 穿着日期（唯一性约束：User+Date） |

---

## 3. 存储策略 (Object Storage)

图片是系统的核心资产，存储于 Supabase Storage 的 `wardrobe` Bucket。

*   **路径规范**: `/{user_id}/{item_id}.jpg`
*   **权限**: 仅 Bucket 所有者（对应的 `user_id`）具备读取和写入权限。
*   **优化**: Streamlit 展示时，建议在 URL 后添加 Supabase 的转换参数（如 `?width=300`）以减少移动端流量消耗。

---

## 4. 关键计算逻辑 (Core Queries)

1.  **CPW (Cost per Wear) 计算**:
    *   `Logic`: 查询 `Items.price` / (该单品在 `Outfit_Items` 中关联的所有 `Outfits` 被 `Logs` 记录的总次数)。
    *   `Trigger`: 每次进入统计页面时实时计算（由于数据量级小，无需预计算）。

2.  **数据安全 (RLS - Row Level Security)**:
    *   所有表必须开启 RLS。
    *   Policy: `USING (auth.uid() = user_id)`。

---

## 5. 扩展性考虑 (Future-Proofing)

*   **Color API**: 预留 `color_hex` 字段，方便未来接入自动色彩提取。
*   **Archive 机制**: 设定 `is_archived` 标志位，当衣服扔掉或卖掉时，保留历史 Log，但不再出现在“可选单品”中。
