"""
图片处理工具
提供图片压缩、上传、下载等功能
"""

import io
from typing import Optional, Tuple
from uuid import UUID
from PIL import Image

from supabase import Client
from src.config import get_supabase, Config


class ImageHandler:
    """图片处理类"""

    def __init__(self) -> None:
        """初始化图片处理器"""
        self.client: Client = get_supabase()
        self.bucket_name = Config.SUPABASE_BUCKET_NAME
        self.max_width = Config.MAX_IMAGE_WIDTH
        self.quality = Config.IMAGE_QUALITY

    def process_and_upload(
        self,
        image_file: bytes,
        user_id: UUID,
        item_id: UUID,
        file_extension: str = "jpg"
    ) -> Optional[str]:
        """
        处理图片并上传到 Supabase Storage

        Args:
            image_file: 图片文件的字节数据
            user_id: 用户 ID
            item_id: 单品 ID
            file_extension: 文件扩展名，默认为 jpg

        Returns:
            Optional[str]: 上传成功返回图片路径，失败返回 None

        Raises:
            Exception: 图片处理或上传异常
        """
        try:
            # 1. 处理图片（压缩和格式转换）
            processed_image = self._process_image(image_file)

            # 2. 生成存储路径
            file_path = self._generate_file_path(user_id, item_id, file_extension)

            # 3. 上传到 Supabase Storage
            success = self._upload_to_storage(processed_image, file_path)

            if success:
                return file_path

            return None

        except Exception as e:
            raise Exception(f"图片处理和上传失败: {str(e)}")

    def _process_image(self, image_bytes: bytes) -> bytes:
        """
        处理图片：压缩和格式转换

        Args:
            image_bytes: 原始图片字节数据

        Returns:
            bytes: 处理后的图片字节数据
        """
        try:
            # 打开图片
            image = Image.open(io.BytesIO(image_bytes))

            # 转换 RGBA 为 RGB（如果需要）
            if image.mode in ("RGBA", "LA", "P"):
                # 创建白色背景
                background = Image.new("RGB", image.size, (255, 255, 255))
                if image.mode == "P":
                    image = image.convert("RGBA")
                background.paste(image, mask=image.split()[-1] if image.mode in ("RGBA", "LA") else None)
                image = background

            # 等比例缩放
            if image.width > self.max_width:
                ratio = self.max_width / image.width
                new_height = int(image.height * ratio)
                image = image.resize((self.max_width, new_height), Image.Resampling.LANCZOS)

            # 转换为 JPEG 格式
            output = io.BytesIO()
            image.save(output, format="JPEG", quality=self.quality, optimize=True)
            output.seek(0)

            return output.getvalue()

        except Exception as e:
            raise Exception(f"图片处理失败: {str(e)}")

    def _generate_file_path(self, user_id: UUID, item_id: UUID, extension: str) -> str:
        """
        生成存储路径

        Args:
            user_id: 用户 ID
            item_id: 单品 ID
            extension: 文件扩展名

        Returns:
            str: 文件路径
        """
        return f"{user_id}/{item_id}.{extension}"

    def _upload_to_storage(self, image_bytes: bytes, file_path: str) -> bool:
        """
        上传图片到 Supabase Storage

        Args:
            image_bytes: 图片字节数据
            file_path: 存储路径

        Returns:
            bool: 上传是否成功
        """
        try:
            response = self.client.storage.from_(self.bucket_name).upload(
                path=file_path,
                file=image_bytes,
                file_options={
                    "content-type": "image/jpeg",
                    "upsert": "true"  # 如果文件已存在则覆盖
                }
            )

            return True

        except Exception as e:
            raise Exception(f"上传到 Storage 失败: {str(e)}")

    def get_public_url(self, file_path: str, width: Optional[int] = None) -> str:
        """
        获取图片的公开访问 URL

        Args:
            file_path: 图片路径
            width: 可选的图片宽度（用于缩略图）

        Returns:
            str: 图片访问 URL
        """
        try:
            url = self.client.storage.from_(self.bucket_name).get_public_url(file_path)

            # 添加宽度参数用于缩略图
            if width:
                url = f"{url}?width={width}"

            return url

        except Exception as e:
            raise Exception(f"获取图片 URL 失败: {str(e)}")

    def download_image(self, file_path: str) -> Optional[bytes]:
        """
        从 Storage 下载图片

        Args:
            file_path: 图片路径

        Returns:
            Optional[bytes]: 图片字节数据，失败返回 None
        """
        try:
            response = self.client.storage.from_(self.bucket_name).download(file_path)
            return response

        except Exception as e:
            raise Exception(f"下载图片失败: {str(e)}")

    def delete_image(self, file_path: str) -> bool:
        """
        从 Storage 删除图片

        Args:
            file_path: 图片路径

        Returns:
            bool: 删除是否成功
        """
        try:
            self.client.storage.from_(self.bucket_name).remove([file_path])
            return True

        except Exception as e:
            raise Exception(f"删除图片失败: {str(e)}")

    def validate_image(self, image_bytes: bytes) -> Tuple[bool, Optional[str]]:
        """
        验证图片是否有效

        Args:
            image_bytes: 图片字节数据

        Returns:
            Tuple[bool, Optional[str]]: (是否有效, 错误信息)
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))

            # 检查图片格式
            if image.format not in ["JPEG", "PNG", "JPG", "WEBP"]:
                return False, f"不支持的图片格式: {image.format}。请使用 JPEG、PNG 或 WEBP 格式"

            # 检查图片尺寸
            if image.width < 100 or image.height < 100:
                return False, "图片尺寸过小，宽度和高度至少为 100px"

            # 检查文件大小（限制为 10MB）
            max_size = 10 * 1024 * 1024  # 10MB
            if len(image_bytes) > max_size:
                return False, "图片文件过大，请选择小于 10MB 的图片"

            return True, None

        except Exception as e:
            return False, f"图片验证失败: {str(e)}"

    def get_image_info(self, image_bytes: bytes) -> dict:
        """
        获取图片信息

        Args:
            image_bytes: 图片字节数据

        Returns:
            dict: 图片信息字典
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))

            return {
                "format": image.format,
                "mode": image.mode,
                "width": image.width,
                "height": image.height,
                "size_bytes": len(image_bytes),
                "size_kb": round(len(image_bytes) / 1024, 2),
                "size_mb": round(len(image_bytes) / (1024 * 1024), 2)
            }

        except Exception as e:
            raise Exception(f"获取图片信息失败: {str(e)}")


# 导出便捷函数
def get_image_handler() -> ImageHandler:
    """
    获取图片处理器实例

    Returns:
        ImageHandler: 图片处理器实例
    """
    return ImageHandler()
