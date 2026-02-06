"""
单品数据模型
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID


class ItemCategory(str, Enum):
    """单品分类枚举"""
    TOP = "top"              # 上装
    BOTTOM = "bottom"        # 下装
    DRESS = "dress"          # 连衣裙
    SHOES = "shoes"          # 鞋履
    ACCESSORY = "accessory"  # 配饰
    BAG = "bag"              # 包袋

    @classmethod
    def get_display_name(cls, category: "ItemCategory") -> str:
        """获取分类的中文显示名称"""
        display_names = {
            cls.TOP: "上装",
            cls.BOTTOM: "下装",
            cls.DRESS: "连衣裙",
            cls.SHOES: "鞋履",
            cls.ACCESSORY: "配饰",
            cls.BAG: "包袋"
        }
        return display_names.get(category, category.value)


class ItemSeason(str, Enum):
    """季节属性枚举"""
    SPRING = "spring"          # 春
    SUMMER = "summer"          # 夏
    AUTUMN = "autumn"          # 秋
    WINTER = "winter"          # 冬
    ALL_SEASON = "all_season"  # 四季通用

    @classmethod
    def get_display_name(cls, season: "ItemSeason") -> str:
        """获取季节的中文显示名称"""
        display_names = {
            cls.SPRING: "春季",
            cls.SUMMER: "夏季",
            cls.AUTUMN: "秋季",
            cls.WINTER: "冬季",
            cls.ALL_SEASON: "四季通用"
        }
        return display_names.get(season, season.value)


class ItemStatus(str, Enum):
    """单品状态枚举"""
    ACTIVE = "active"      # 在库
    WASHING = "washing"    # 洗涤中
    ARCHIVED = "archived"  # 已清理

    @classmethod
    def get_display_name(cls, status: "ItemStatus") -> str:
        """获取状态的中文显示名称"""
        display_names = {
            cls.ACTIVE: "在库",
            cls.WASHING: "洗涤中",
            cls.ARCHIVED: "已清理"
        }
        return display_names.get(status, status.value)


@dataclass
class Item:
    """单品数据模型"""
    user_id: UUID
    image_path: str
    category: ItemCategory
    season: ItemSeason
    id: Optional[UUID] = None
    price: Decimal = field(default=Decimal("0.00"))
    status: ItemStatus = ItemStatus.ACTIVE
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        """初始化后验证"""
        if self.price < 0:
            raise ValueError("价格不能为负数")

        # 确保枚举类型正确
        if isinstance(self.category, str):
            self.category = ItemCategory(self.category)
        if isinstance(self.season, str):
            self.season = ItemSeason(self.season)
        if isinstance(self.status, str):
            self.status = ItemStatus(self.status)

    def to_dict(self) -> dict:
        """转换为字典格式（用于数据库插入）"""
        data = {
            "user_id": str(self.user_id),
            "image_path": self.image_path,
            "category": self.category.value,
            "season": self.season.value,
            "price": float(self.price),
            "status": self.status.value
        }

        if self.id:
            data["id"] = str(self.id)

        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Item":
        """从字典创建 Item 实例"""
        return cls(
            id=UUID(data["id"]) if data.get("id") else None,
            user_id=UUID(data["user_id"]),
            image_path=data["image_path"],
            category=ItemCategory(data["category"]),
            season=ItemSeason(data["season"]),
            price=Decimal(str(data.get("price", "0.00"))),
            status=ItemStatus(data.get("status", "active")),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def get_category_display(self) -> str:
        """获取分类的中文显示名称"""
        return ItemCategory.get_display_name(self.category)

    def get_season_display(self) -> str:
        """获取季节的中文显示名称"""
        return ItemSeason.get_display_name(self.season)

    def get_status_display(self) -> str:
        """获取状态的中文显示名称"""
        return ItemStatus.get_display_name(self.status)
