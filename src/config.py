"""
Supabase 配置与连接管理模块
提供 Supabase 客户端的单例实例和配置参数
"""

import os
from typing import Optional
from dotenv import load_dotenv
from supabase import create_client, Client

# 加载环境变量
load_dotenv()


class Config:
    """应用配置类"""

    # Supabase 配置
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")

    # Storage 配置
    SUPABASE_BUCKET_NAME: str = os.getenv("SUPABASE_BUCKET_NAME", "wardrobe")

    # 应用配置
    APP_TIMEZONE: str = os.getenv("APP_TIMEZONE", "Asia/Shanghai")
    MAX_IMAGE_WIDTH: int = int(os.getenv("MAX_IMAGE_WIDTH", "1080"))
    IMAGE_QUALITY: int = int(os.getenv("IMAGE_QUALITY", "85"))

    @classmethod
    def validate(cls) -> None:
        """
        验证必需的配置是否已设置

        Raises:
            ValueError: 当必需的配置缺失时
        """
        if not cls.SUPABASE_URL:
            raise ValueError("SUPABASE_URL environment variable is not set")
        if not cls.SUPABASE_KEY:
            raise ValueError("SUPABASE_KEY environment variable is not set")


class SupabaseClient:
    """Supabase 客户端单例"""

    _instance: Optional[Client] = None

    @classmethod
    def get_client(cls) -> Client:
        """
        获取 Supabase 客户端实例（单例模式）

        Returns:
            Client: Supabase 客户端实例

        Raises:
            ValueError: 当配置验证失败时
        """
        if cls._instance is None:
            Config.validate()
            cls._instance = create_client(
                Config.SUPABASE_URL,
                Config.SUPABASE_KEY
            )
        return cls._instance

    @classmethod
    def reset_client(cls) -> None:
        """重置客户端实例（用于测试）"""
        cls._instance = None


# 导出便捷函数
def get_supabase() -> Client:
    """
    获取 Supabase 客户端的便捷函数

    Returns:
        Client: Supabase 客户端实例
    """
    return SupabaseClient.get_client()
