-- ============================================
-- OOTD Private Manager - Database Schema
-- 版本: v1.0 (MVP)
-- 说明: 衣橱数字化管理系统的数据库结构定义
-- ============================================

-- 启用 UUID 扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- 1. 枚举类型定义 (Enum Types)
-- ============================================

-- 单品分类
CREATE TYPE item_category AS ENUM (
    'top',          -- 上装
    'bottom',       -- 下装
    'dress',        -- 连衣裙
    'shoes',        -- 鞋履
    'accessory',    -- 配饰
    'bag'           -- 包袋
);

-- 季节属性
CREATE TYPE item_season AS ENUM (
    'spring',       -- 春
    'summer',       -- 夏
    'autumn',       -- 秋
    'winter',       -- 冬
    'all_season'    -- 四季通用
);

-- 单品状态
CREATE TYPE item_status AS ENUM (
    'active',       -- 在库 (1)
    'washing',      -- 洗涤中 (2)
    'archived'      -- 已清理 (3)
);

-- ============================================
-- 2. 核心数据表 (Core Tables)
-- ============================================

-- 2.1 单品表 (Items)
CREATE TABLE items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    image_path TEXT NOT NULL,
    category item_category NOT NULL,
    season item_season NOT NULL,
    price DECIMAL(10, 2) DEFAULT 0.00,
    status item_status DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW())
);

-- 2.2 组合表 (Outfits)
CREATE TABLE outfits (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    note TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW())
);

-- 2.3 组合-单品关联表 (Outfit_Items)
CREATE TABLE outfit_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outfit_id UUID NOT NULL REFERENCES outfits(id) ON DELETE CASCADE,
    item_id UUID NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW()),
    UNIQUE(outfit_id, item_id)
);

-- 2.4 穿搭日历记录表 (Logs)
CREATE TABLE logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    outfit_id UUID NOT NULL REFERENCES outfits(id) ON DELETE CASCADE,
    log_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('Asia/Shanghai', NOW()),
    UNIQUE(user_id, log_date)
);

-- ============================================
-- 3. 索引优化 (Indexes)
-- ============================================

-- Items 表索引
CREATE INDEX idx_items_user_id ON items(user_id);
CREATE INDEX idx_items_category ON items(category);
CREATE INDEX idx_items_season ON items(season);
CREATE INDEX idx_items_status ON items(status);
CREATE INDEX idx_items_created_at ON items(created_at DESC);

-- Outfits 表索引
CREATE INDEX idx_outfits_user_id ON outfits(user_id);
CREATE INDEX idx_outfits_rating ON outfits(rating);
CREATE INDEX idx_outfits_created_at ON outfits(created_at DESC);

-- Outfit_Items 表索引
CREATE INDEX idx_outfit_items_outfit_id ON outfit_items(outfit_id);
CREATE INDEX idx_outfit_items_item_id ON outfit_items(item_id);

-- Logs 表索引
CREATE INDEX idx_logs_user_id ON logs(user_id);
CREATE INDEX idx_logs_outfit_id ON logs(outfit_id);
CREATE INDEX idx_logs_log_date ON logs(log_date DESC);

-- ============================================
-- 4. 触发器函数 (Trigger Functions)
-- ============================================

-- 自动更新 updated_at 时间戳
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = TIMEZONE('Asia/Shanghai', NOW());
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 为 Items 表添加触发器
CREATE TRIGGER update_items_updated_at
    BEFORE UPDATE ON items
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 为 Outfits 表添加触发器
CREATE TRIGGER update_outfits_updated_at
    BEFORE UPDATE ON outfits
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 5. 行级安全策略 (Row Level Security)
-- ============================================

-- 启用 RLS
ALTER TABLE items ENABLE ROW LEVEL SECURITY;
ALTER TABLE outfits ENABLE ROW LEVEL SECURITY;
ALTER TABLE outfit_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE logs ENABLE ROW LEVEL SECURITY;

-- Items 表策略
CREATE POLICY "Users can view their own items"
    ON items FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own items"
    ON items FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own items"
    ON items FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own items"
    ON items FOR DELETE
    USING (auth.uid() = user_id);

-- Outfits 表策略
CREATE POLICY "Users can view their own outfits"
    ON outfits FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own outfits"
    ON outfits FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own outfits"
    ON outfits FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own outfits"
    ON outfits FOR DELETE
    USING (auth.uid() = user_id);

-- Outfit_Items 表策略（通过 outfit 关联验证权限）
CREATE POLICY "Users can view their own outfit_items"
    ON outfit_items FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM outfits
            WHERE outfits.id = outfit_items.outfit_id
            AND outfits.user_id = auth.uid()
        )
    );

CREATE POLICY "Users can insert their own outfit_items"
    ON outfit_items FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM outfits
            WHERE outfits.id = outfit_items.outfit_id
            AND outfits.user_id = auth.uid()
        )
    );

CREATE POLICY "Users can delete their own outfit_items"
    ON outfit_items FOR DELETE
    USING (
        EXISTS (
            SELECT 1 FROM outfits
            WHERE outfits.id = outfit_items.outfit_id
            AND outfits.user_id = auth.uid()
        )
    );

-- Logs 表策略
CREATE POLICY "Users can view their own logs"
    ON logs FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own logs"
    ON logs FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own logs"
    ON logs FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own logs"
    ON logs FOR DELETE
    USING (auth.uid() = user_id);

-- ============================================
-- 6. 存储桶策略 (Storage Bucket Policies)
-- ============================================

-- 说明：以下 SQL 需要在 Supabase Dashboard 的 Storage 部分执行

-- 创建 wardrobe bucket（在 Dashboard 中手动创建）
-- Bucket Name: wardrobe
-- Public: false (私有)

-- Storage 策略（在 Storage Policies 中添加）

-- 允许用户上传自己的图片
-- Policy Name: Users can upload their own images
-- Operation: INSERT
-- Policy Definition:
-- (bucket_id = 'wardrobe' AND (storage.foldername(name))[1] = auth.uid()::text)

-- 允许用户查看自己的图片
-- Policy Name: Users can view their own images
-- Operation: SELECT
-- Policy Definition:
-- (bucket_id = 'wardrobe' AND (storage.foldername(name))[1] = auth.uid()::text)

-- 允许用户删除自己的图片
-- Policy Name: Users can delete their own images
-- Operation: DELETE
-- Policy Definition:
-- (bucket_id = 'wardrobe' AND (storage.foldername(name))[1] = auth.uid()::text)

-- ============================================
-- 7. 视图和辅助函数 (Views & Helper Functions)
-- ============================================

-- 7.1 获取单品穿着频次的函数
CREATE OR REPLACE FUNCTION get_item_wear_count(item_uuid UUID)
RETURNS INTEGER AS $$
DECLARE
    wear_count INTEGER;
BEGIN
    SELECT COUNT(DISTINCT logs.id) INTO wear_count
    FROM logs
    JOIN outfit_items ON logs.outfit_id = outfit_items.outfit_id
    WHERE outfit_items.item_id = item_uuid;

    RETURN COALESCE(wear_count, 0);
END;
$$ LANGUAGE plpgsql;

-- 7.2 计算单品 CPW (Cost Per Wear) 的函数
CREATE OR REPLACE FUNCTION calculate_cpw(item_uuid UUID)
RETURNS DECIMAL AS $$
DECLARE
    item_price DECIMAL;
    wear_count INTEGER;
    cpw_value DECIMAL;
BEGIN
    -- 获取单品价格
    SELECT price INTO item_price FROM items WHERE id = item_uuid;

    -- 获取穿着次数
    wear_count := get_item_wear_count(item_uuid);

    -- 如果未穿过或价格为0，返回0
    IF wear_count = 0 OR item_price = 0 THEN
        RETURN 0;
    END IF;

    -- 计算 CPW
    cpw_value := item_price / wear_count;

    RETURN ROUND(cpw_value, 2);
END;
$$ LANGUAGE plpgsql;

-- 7.3 获取冷宫单品的视图（90天未穿）
CREATE OR REPLACE VIEW cold_storage_items AS
SELECT
    i.id,
    i.user_id,
    i.image_path,
    i.category,
    i.season,
    i.price,
    i.created_at,
    MAX(l.log_date) as last_worn_date,
    CURRENT_DATE - MAX(l.log_date) as days_since_last_worn
FROM items i
LEFT JOIN outfit_items oi ON i.id = oi.item_id
LEFT JOIN logs l ON oi.outfit_id = l.outfit_id
WHERE i.status = 'active'
GROUP BY i.id
HAVING
    MAX(l.log_date) IS NULL
    OR CURRENT_DATE - MAX(l.log_date) > 90
ORDER BY days_since_last_worn DESC NULLS FIRST;

-- ============================================
-- 8. 初始数据 (Seed Data - Optional)
-- ============================================

-- 注释：生产环境不需要初始数据
-- 如需测试，可以在本地开发环境添加测试数据

-- ============================================
-- Schema 创建完成
-- ============================================

-- 验证表是否创建成功
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
AND table_type = 'BASE TABLE'
ORDER BY table_name;
