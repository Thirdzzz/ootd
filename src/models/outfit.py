"""
组合数据模型
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from uuid import UUID


@dataclass
class Outfit:
    """组合数据模型"""
    user_id: UUID
    id: Optional[UUID] = None
    name: Optional[str] = None
    rating: Optional[int] = None
    note: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    item_ids: List[UUID] = field(default_factory=list)  # 关联的单品 ID 列表

    def __post_init__(self) -> None:
        """初始化后验证"""
        if self.rating is not None:
            if not 1 <= self.rating <= 5:
                raise ValueError("评分必须在 1-5 之间")

    def to_dict(self) -> dict:
        """转换为字典格式（用于数据库插入）"""
        data = {
            "user_id": str(self.user_id)
        }

        if self.id:
            data["id"] = str(self.id)
        if self.name:
            data["name"] = self.name
        if self.rating is not None:
            data["rating"] = self.rating
        if self.note:
            data["note"] = self.note

        return data

    @classmethod
    def from_dict(cls, data: dict, item_ids: Optional[List[UUID]] = None) -> "Outfit":
        """从字典创建 Outfit 实例"""
        return cls(
            id=UUID(data["id"]) if data.get("id") else None,
            user_id=UUID(data["user_id"]),
            name=data.get("name"),
            rating=data.get("rating"),
            note=data.get("note"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            item_ids=item_ids or []
        )

    def get_display_name(self) -> str:
        """
        获取组合的显示名称

        如果没有自定义名称，返回默认格式
        """
        if self.name:
            return self.name

        if self.created_at:
            date_str = self.created_at.strftime("%Y-%m-%d")
            return f"未命名组合 {date_str}"

        return "未命名组合"

    def get_rating_stars(self) -> str:
        """
        获取评分的星星表示

        Returns:
            str: 星星表情符号字符串
        """
        if self.rating is None:
            return "未评分"

        filled_stars = "⭐" * self.rating
        empty_stars = "☆" * (5 - self.rating)
        return filled_stars + empty_stars

    def add_item(self, item_id: UUID) -> None:
        """
        添加单品到组合

        Args:
            item_id: 单品 ID
        """
        if item_id not in self.item_ids:
            self.item_ids.append(item_id)

    def remove_item(self, item_id: UUID) -> None:
        """
        从组合中移除单品

        Args:
            item_id: 单品 ID
        """
        if item_id in self.item_ids:
            self.item_ids.remove(item_id)

    def has_items(self) -> bool:
        """检查组合是否包含单品"""
        return len(self.item_ids) > 0

    def item_count(self) -> int:
        """获取组合中单品的数量"""
        return len(self.item_ids)
