"""
组合服务层
提供组合的 CRUD 操作
"""

from typing import List, Optional
from uuid import UUID

from supabase import Client
from src.config import get_supabase
from src.models.outfit import Outfit


class OutfitService:
    """组合服务类"""

    def __init__(self) -> None:
        """初始化组合服务"""
        self.client: Client = get_supabase()
        self.outfits_table = "outfits"
        self.outfit_items_table = "outfit_items"

    def create(self, outfit: Outfit) -> Optional[Outfit]:
        """
        创建新组合

        Args:
            outfit: 组合对象

        Returns:
            Optional[Outfit]: 创建成功返回组合对象，失败返回 None

        Raises:
            Exception: 数据库操作异常
        """
        try:
            # 1. 创建组合记录
            outfit_data = outfit.to_dict()
            response = self.client.table(self.outfits_table).insert(outfit_data).execute()

            if not response.data:
                return None

            created_outfit = response.data[0]
            outfit_id = created_outfit["id"]

            # 2. 如果有关联的单品，创建关联记录
            if outfit.item_ids:
                outfit_items_data = [
                    {"outfit_id": outfit_id, "item_id": str(item_id)}
                    for item_id in outfit.item_ids
                ]
                self.client.table(self.outfit_items_table).insert(outfit_items_data).execute()

            # 3. 返回完整的组合对象
            return Outfit.from_dict(created_outfit, outfit.item_ids)

        except Exception as e:
            raise Exception(f"创建组合失败: {str(e)}")

    def get_by_id(self, outfit_id: UUID, include_items: bool = True) -> Optional[Outfit]:
        """
        根据 ID 获取组合

        Args:
            outfit_id: 组合 ID
            include_items: 是否包含关联的单品 ID

        Returns:
            Optional[Outfit]: 找到返回组合对象，未找到返回 None
        """
        try:
            response = self.client.table(self.outfits_table)\
                .select("*")\
                .eq("id", str(outfit_id))\
                .execute()

            if not response.data:
                return None

            outfit_data = response.data[0]

            # 获取关联的单品 ID
            item_ids = []
            if include_items:
                item_ids = self._get_outfit_item_ids(outfit_id)

            return Outfit.from_dict(outfit_data, item_ids)

        except Exception as e:
            raise Exception(f"获取组合失败: {str(e)}")

    def get_by_user(
        self,
        user_id: UUID,
        min_rating: Optional[int] = None,
        limit: Optional[int] = None,
        include_items: bool = True
    ) -> List[Outfit]:
        """
        获取用户的组合列表（支持筛选）

        Args:
            user_id: 用户 ID
            min_rating: 可选的最低评分筛选
            limit: 可选的数量限制
            include_items: 是否包含关联的单品 ID

        Returns:
            List[Outfit]: 组合列表
        """
        try:
            query = self.client.table(self.outfits_table)\
                .select("*")\
                .eq("user_id", str(user_id))\
                .order("created_at", desc=True)

            if min_rating:
                query = query.gte("rating", min_rating)

            if limit:
                query = query.limit(limit)

            response = query.execute()

            if not response.data:
                return []

            outfits = []
            for outfit_data in response.data:
                item_ids = []
                if include_items:
                    item_ids = self._get_outfit_item_ids(UUID(outfit_data["id"]))

                outfits.append(Outfit.from_dict(outfit_data, item_ids))

            return outfits

        except Exception as e:
            raise Exception(f"获取组合列表失败: {str(e)}")

    def update(self, outfit_id: UUID, updates: dict) -> Optional[Outfit]:
        """
        更新组合信息

        Args:
            outfit_id: 组合 ID
            updates: 需要更新的字段字典

        Returns:
            Optional[Outfit]: 更新成功返回组合对象，失败返回 None
        """
        try:
            # 过滤掉 None 值和 item_ids
            filtered_updates = {
                k: v for k, v in updates.items()
                if v is not None and k != "item_ids"
            }

            response = self.client.table(self.outfits_table)\
                .update(filtered_updates)\
                .eq("id", str(outfit_id))\
                .execute()

            if response.data:
                item_ids = self._get_outfit_item_ids(outfit_id)
                return Outfit.from_dict(response.data[0], item_ids)

            return None

        except Exception as e:
            raise Exception(f"更新组合失败: {str(e)}")

    def delete(self, outfit_id: UUID) -> bool:
        """
        删除组合（会级联删除关联记录）

        Args:
            outfit_id: 组合 ID

        Returns:
            bool: 删除是否成功
        """
        try:
            response = self.client.table(self.outfits_table)\
                .delete()\
                .eq("id", str(outfit_id))\
                .execute()

            return True

        except Exception as e:
            raise Exception(f"删除组合失败: {str(e)}")

    def add_item(self, outfit_id: UUID, item_id: UUID) -> bool:
        """
        向组合中添加单品

        Args:
            outfit_id: 组合 ID
            item_id: 单品 ID

        Returns:
            bool: 添加是否成功
        """
        try:
            data = {
                "outfit_id": str(outfit_id),
                "item_id": str(item_id)
            }
            self.client.table(self.outfit_items_table).insert(data).execute()
            return True

        except Exception as e:
            raise Exception(f"添加单品到组合失败: {str(e)}")

    def remove_item(self, outfit_id: UUID, item_id: UUID) -> bool:
        """
        从组合中移除单品

        Args:
            outfit_id: 组合 ID
            item_id: 单品 ID

        Returns:
            bool: 移除是否成功
        """
        try:
            self.client.table(self.outfit_items_table)\
                .delete()\
                .eq("outfit_id", str(outfit_id))\
                .eq("item_id", str(item_id))\
                .execute()
            return True

        except Exception as e:
            raise Exception(f"从组合中移除单品失败: {str(e)}")

    def _get_outfit_item_ids(self, outfit_id: UUID) -> List[UUID]:
        """
        获取组合关联的单品 ID 列表（内部方法）

        Args:
            outfit_id: 组合 ID

        Returns:
            List[UUID]: 单品 ID 列表
        """
        try:
            response = self.client.table(self.outfit_items_table)\
                .select("item_id")\
                .eq("outfit_id", str(outfit_id))\
                .execute()

            if response.data:
                return [UUID(item["item_id"]) for item in response.data]

            return []

        except Exception:
            return []

    def count_by_user(self, user_id: UUID) -> int:
        """
        统计用户组合数量

        Args:
            user_id: 用户 ID

        Returns:
            int: 组合数量
        """
        try:
            response = self.client.table(self.outfits_table)\
                .select("id", count="exact")\
                .eq("user_id", str(user_id))\
                .execute()

            return response.count if response.count else 0

        except Exception as e:
            raise Exception(f"统计组合数量失败: {str(e)}")
