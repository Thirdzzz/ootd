"""
日志服务层
提供穿搭日志的 CRUD 操作
"""

from datetime import date, datetime, timedelta
from typing import List, Optional, Dict
from uuid import UUID

from supabase import Client
from src.config import get_supabase
from src.models.log import Log


class LogService:
    """日志服务类"""

    def __init__(self) -> None:
        """初始化日志服务"""
        self.client: Client = get_supabase()
        self.table_name = "logs"

    def create(self, log: Log) -> Optional[Log]:
        """
        创建新日志记录

        Args:
            log: 日志对象

        Returns:
            Optional[Log]: 创建成功返回日志对象，失败返回 None

        Raises:
            Exception: 数据库操作异常
        """
        try:
            data = log.to_dict()
            response = self.client.table(self.table_name).insert(data).execute()

            if response.data:
                return Log.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"创建日志失败: {str(e)}")

    def get_by_id(self, log_id: UUID) -> Optional[Log]:
        """
        根据 ID 获取日志

        Args:
            log_id: 日志 ID

        Returns:
            Optional[Log]: 找到返回日志对象，未找到返回 None
        """
        try:
            response = self.client.table(self.table_name)\
                .select("*")\
                .eq("id", str(log_id))\
                .execute()

            if response.data:
                return Log.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"获取日志失败: {str(e)}")

    def get_by_date(self, user_id: UUID, log_date: date) -> Optional[Log]:
        """
        根据日期获取日志（每天仅一条记录）

        Args:
            user_id: 用户 ID
            log_date: 日志日期

        Returns:
            Optional[Log]: 找到返回日志对象，未找到返回 None
        """
        try:
            response = self.client.table(self.table_name)\
                .select("*")\
                .eq("user_id", str(user_id))\
                .eq("log_date", log_date.isoformat())\
                .execute()

            if response.data:
                return Log.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"获取日期日志失败: {str(e)}")

    def get_by_user(
        self,
        user_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: Optional[int] = None
    ) -> List[Log]:
        """
        获取用户的日志列表（支持日期范围筛选）

        Args:
            user_id: 用户 ID
            start_date: 可选的开始日期
            end_date: 可选的结束日期
            limit: 可选的数量限制

        Returns:
            List[Log]: 日志列表
        """
        try:
            query = self.client.table(self.table_name)\
                .select("*")\
                .eq("user_id", str(user_id))\
                .order("log_date", desc=True)

            if start_date:
                query = query.gte("log_date", start_date.isoformat())

            if end_date:
                query = query.lte("log_date", end_date.isoformat())

            if limit:
                query = query.limit(limit)

            response = query.execute()

            if response.data:
                return [Log.from_dict(log_data) for log_data in response.data]

            return []

        except Exception as e:
            raise Exception(f"获取日志列表失败: {str(e)}")

    def get_by_month(self, user_id: UUID, year: int, month: int) -> List[Log]:
        """
        获取指定月份的日志列表

        Args:
            user_id: 用户 ID
            year: 年份
            month: 月份 (1-12)

        Returns:
            List[Log]: 日志列表
        """
        start_date = date(year, month, 1)

        # 计算下个月的第一天，然后减一天得到本月最后一天
        if month == 12:
            end_date = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)

        return self.get_by_user(user_id, start_date, end_date)

    def update(self, log_id: UUID, outfit_id: UUID) -> Optional[Log]:
        """
        更新日志的组合

        Args:
            log_id: 日志 ID
            outfit_id: 新的组合 ID

        Returns:
            Optional[Log]: 更新成功返回日志对象，失败返回 None
        """
        try:
            response = self.client.table(self.table_name)\
                .update({"outfit_id": str(outfit_id)})\
                .eq("id", str(log_id))\
                .execute()

            if response.data:
                return Log.from_dict(response.data[0])

            return None

        except Exception as e:
            raise Exception(f"更新日志失败: {str(e)}")

    def delete(self, log_id: UUID) -> bool:
        """
        删除日志

        Args:
            log_id: 日志 ID

        Returns:
            bool: 删除是否成功
        """
        try:
            response = self.client.table(self.table_name)\
                .delete()\
                .eq("id", str(log_id))\
                .execute()

            return True

        except Exception as e:
            raise Exception(f"删除日志失败: {str(e)}")

    def delete_by_date(self, user_id: UUID, log_date: date) -> bool:
        """
        删除指定日期的日志

        Args:
            user_id: 用户 ID
            log_date: 日志日期

        Returns:
            bool: 删除是否成功
        """
        try:
            self.client.table(self.table_name)\
                .delete()\
                .eq("user_id", str(user_id))\
                .eq("log_date", log_date.isoformat())\
                .execute()

            return True

        except Exception as e:
            raise Exception(f"删除日期日志失败: {str(e)}")

    def count_by_user(self, user_id: UUID) -> int:
        """
        统计用户日志数量

        Args:
            user_id: 用户 ID

        Returns:
            int: 日志数量
        """
        try:
            response = self.client.table(self.table_name)\
                .select("id", count="exact")\
                .eq("user_id", str(user_id))\
                .execute()

            return response.count if response.count else 0

        except Exception as e:
            raise Exception(f"统计日志数量失败: {str(e)}")

    def get_calendar_data(self, user_id: UUID, year: int, month: int) -> Dict[str, UUID]:
        """
        获取日历数据（日期 -> 组合 ID 的映射）

        Args:
            user_id: 用户 ID
            year: 年份
            month: 月份

        Returns:
            Dict[str, UUID]: 日期字符串到组合 ID 的映射
        """
        logs = self.get_by_month(user_id, year, month)

        return {
            log.log_date.isoformat(): log.outfit_id
            for log in logs
        }

    def has_log_on_date(self, user_id: UUID, log_date: date) -> bool:
        """
        检查指定日期是否已有日志

        Args:
            user_id: 用户 ID
            log_date: 日志日期

        Returns:
            bool: 是否存在日志
        """
        log = self.get_by_date(user_id, log_date)
        return log is not None
