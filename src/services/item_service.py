"""
单品服务层
提供单品的 CRUD 操作
"""

from typing import List, Optional
from uuid import UUID

from supabase import Client
from src.config import get_supabase
from src.models.item import Item, ItemCategory, ItemSeason, ItemStatus


class ItemService:
    """单品服务类"""

    def __init__(self) -> None:
        """初始化单品服务"""
        self.client: Client = get_supabase()
        self.table_name = "items"

    def create(self, item: Item) -> Optional[Item]:
        """
        创建新单品

        Args:
            item: 单品对象

        Returns:
            Optional[Item]: 创建成功返回单品对象，失败返回 None

        Raises:
            Exception: 数据库操作异常
        """
        try:
            data = item.to_dict()
            response = self.client.table(self.table_name).insert(data).execute()

            if response.data:
                return Item.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"创建单品失败: {str(e)}")

    def get_by_id(self, item_id: UUID) -> Optional[Item]:
        """
        根据 ID 获取单品

        Args:
            item_id: 单品 ID

        Returns:
            Optional[Item]: 找到返回单品对象，未找到返回 None
        """
        try:
            response = self.client.table(self.table_name)\
                .select("*")\
                .eq("id", str(item_id))\
                .execute()

            if response.data:
                return Item.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"获取单品失败: {str(e)}")

    def get_by_user(
        self,
        user_id: UUID,
        category: Optional[ItemCategory] = None,
        season: Optional[ItemSeason] = None,
        status: Optional[ItemStatus] = None,
        limit: Optional[int] = None
    ) -> List[Item]:
        """
        获取用户的单品列表（支持筛选）

        Args:
            user_id: 用户 ID
            category: 可选的分类筛选
            season: 可选的季节筛选
            status: 可选的状态筛选
            limit: 可选的数量限制

        Returns:
            List[Item]: 单品列表
        """
        try:
            query = self.client.table(self.table_name)\
                .select("*")\
                .eq("user_id", str(user_id))\
                .order("created_at", desc=True)

            if category:
                query = query.eq("category", category.value)

            if season:
                query = query.eq("season", season.value)

            if status:
                query = query.eq("status", status.value)

            if limit:
                query = query.limit(limit)

            response = query.execute()

            if response.data:
                return [Item.from_dict(item_data) for item_data in response.data]

            return []

        except Exception as e:
            raise Exception(f"获取单品列表失败: {str(e)}")

    def update(self, item_id: UUID, updates: dict) -> Optional[Item]:
        """
        更新单品信息

        Args:
            item_id: 单品 ID
            updates: 需要更新的字段字典

        Returns:
            Optional[Item]: 更新成功返回单品对象，失败返回 None
        """
        try:
            # 过滤掉 None 值
            filtered_updates = {k: v for k, v in updates.items() if v is not None}

            # 转换枚举类型为字符串值
            if "category" in filtered_updates and isinstance(filtered_updates["category"], ItemCategory):
                filtered_updates["category"] = filtered_updates["category"].value
            if "season" in filtered_updates and isinstance(filtered_updates["season"], ItemSeason):
                filtered_updates["season"] = filtered_updates["season"].value
            if "status" in filtered_updates and isinstance(filtered_updates["status"], ItemStatus):
                filtered_updates["status"] = filtered_updates["status"].value

            response = self.client.table(self.table_name)\
                .update(filtered_updates)\
                .eq("id", str(item_id))\
                .execute()

            if response.data:
                return Item.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"更新单品失败: {str(e)}")

    def delete(self, item_id: UUID) -> bool:
        """
        删除单品（硬删除）

        Args:
            item_id: 单品 ID

        Returns:
            bool: 删除是否成功
        """
        try:
            response = self.client.table(self.table_name)\
                .delete()\
                .eq("id", str(item_id))\
                .execute()

            return True

        except Exception as e:
            raise Exception(f"删除单品失败: {str(e)}")

    def archive(self, item_id: UUID) -> Optional[Item]:
        """
        归档单品（软删除）

        Args:
            item_id: 单品 ID

        Returns:
            Optional[Item]: 归档成功返回单品对象，失败返回 None
        """
        return self.update(item_id, {"status": ItemStatus.ARCHIVED})

    def count_by_user(self, user_id: UUID, status: Optional[ItemStatus] = None) -> int:
        """
        统计用户单品数量

        Args:
            user_id: 用户 ID
            status: 可选的状态筛选

        Returns:
            int: 单品数量
        """
        try:
            query = self.client.table(self.table_name)\
                .select("id", count="exact")\
                .eq("user_id", str(user_id))

            if status:
                query = query.eq("status", status.value)

            response = query.execute()

            return response.count if response.count else 0

        except Exception as e:
            raise Exception(f"统计单品数量失败: {str(e)}")

    def get_wear_count(self, item_id: UUID) -> int:
        """
        获取单品的穿着次数

        Args:
            item_id: 单品 ID

        Returns:
            int: 穿着次数
        """
        try:
            # 调用数据库函数
            response = self.client.rpc("get_item_wear_count", {"item_uuid": str(item_id)}).execute()

            if response.data is not None:
                return int(response.data)

            return 0

        except Exception as e:
            # 如果函数不存在，使用查询方式
            try:
                response = self.client.table("outfit_items")\
                    .select("outfit_id")\
                    .eq("item_id", str(item_id))\
                    .execute()

                if not response.data:
                    return 0

                outfit_ids = [item["outfit_id"] for item in response.data]

                log_response = self.client.table("logs")\
                    .select("id", count="exact")\
                    .in_("outfit_id", outfit_ids)\
                    .execute()

                return log_response.count if log_response.count else 0

            except Exception as inner_e:
                raise Exception(f"获取穿着次数失败: {str(inner_e)}")

    def calculate_cpw(self, item_id: UUID) -> float:
        """
        计算单品的 CPW (Cost Per Wear)

        Args:
            item_id: 单品 ID

        Returns:
            float: CPW 值，如果未穿过或价格为0则返回0
        """
        try:
            item = self.get_by_id(item_id)
            if not item or item.price == 0:
                return 0.0

            wear_count = self.get_wear_count(item_id)
            if wear_count == 0:
                return 0.0

            cpw = float(item.price) / wear_count
            return round(cpw, 2)

        except Exception as e:
            raise Exception(f"计算 CPW 失败: {str(e)}")
