"""
穿搭日志数据模型
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional
from uuid import UUID


@dataclass
class Log:
    """穿搭日志数据模型"""
    user_id: UUID
    outfit_id: UUID
    log_date: date
    id: Optional[UUID] = None
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        """初始化后验证"""
        # 确保 log_date 是 date 类型
        if isinstance(self.log_date, datetime):
            self.log_date = self.log_date.date()
        elif isinstance(self.log_date, str):
            self.log_date = datetime.strptime(self.log_date, "%Y-%m-%d").date()

    def to_dict(self) -> dict:
        """转换为字典格式（用于数据库插入）"""
        data = {
            "user_id": str(self.user_id),
            "outfit_id": str(self.outfit_id),
            "log_date": self.log_date.isoformat()
        }

        if self.id:
            data["id"] = str(self.id)

        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Log":
        """从字典创建 Log 实例"""
        log_date_value = data["log_date"]

        # 处理不同的日期格式
        if isinstance(log_date_value, str):
            log_date = datetime.strptime(log_date_value, "%Y-%m-%d").date()
        elif isinstance(log_date_value, datetime):
            log_date = log_date_value.date()
        else:
            log_date = log_date_value

        return cls(
            id=UUID(data["id"]) if data.get("id") else None,
            user_id=UUID(data["user_id"]),
            outfit_id=UUID(data["outfit_id"]),
            log_date=log_date,
            created_at=data.get("created_at")
        )

    def get_date_display(self, format_str: str = "%Y年%m月%d日") -> str:
        """
        获取格式化的日期显示

        Args:
            format_str: 日期格式字符串

        Returns:
            str: 格式化后的日期字符串
        """
        return self.log_date.strftime(format_str)

    def is_today(self) -> bool:
        """检查是否是今天的记录"""
        return self.log_date == date.today()

    def is_future(self) -> bool:
        """检查是否是未来日期的记录"""
        return self.log_date > date.today()

    def is_past(self) -> bool:
        """检查是否是过去日期的记录"""
        return self.log_date < date.today()

    def days_from_today(self) -> int:
        """
        计算距离今天的天数

        Returns:
            int: 正数表示未来，负数表示过去，0 表示今天
        """
        delta = self.log_date - date.today()
        return delta.days
