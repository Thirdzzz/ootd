"""
我的衣橱页面
单品管理：拍照录入、查看、编辑、删除
"""

import streamlit as st
from uuid import UUID, uuid4
from decimal import Decimal

from src.auth import get_auth_manager
from src.models.item import Item, ItemCategory, ItemSeason, ItemStatus
from src.services.item_service import ItemService
from src.utils.image_handler import get_image_handler
from components.card import (
    render_filter_bar,
    render_empty_state,
    show_success_toast,
    show_error_toast,
    show_info_toast
)


# 页面配置
st.set_page_config(
    page_title="我的衣橱 - OOTD",
    page_icon="👗",
    layout="wide"
)


def main() -> None:
    """主函数"""
    # 验证登录
    auth = get_auth_manager()
    user = auth.require_auth()

    if not user:
        return

    # 初始化服务
    item_service = ItemService()
    image_handler = get_image_handler()

    # 页面标题
    st.title("👗 我的衣橱")

    # 顶部操作栏
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("管理您的所有单品，快速录入新衣服")

    with col2:
        if st.button("➕ 添加新单品", use_container_width=True, type="primary"):
            st.session_state.show_add_form = True

    # 显示添加表单（如果需要）
    if st.session_state.get("show_add_form", False):
        show_add_item_form(item_service, image_handler, user["id"])

    st.markdown("---")

    # 筛选栏
    filters = render_filter_bar(show_category=True, show_season=True, show_status=True)

    # 获取单品列表
    try:
        items = item_service.get_by_user(
            user_id=UUID(user["id"]),
            category=filters.get("category"),
            season=filters.get("season"),
            status=filters.get("status")
        )

        # 显示统计信息
        st.caption(f"共找到 {len(items)} 件单品")

        if items:
            # 网格布局显示单品
            display_items_grid(items, item_service, image_handler, user["id"])
        else:
            render_empty_state(
                icon="🛍️",
                message="衣柜空空如也，快去添加新衣服吧！",
                action_text="添加第一件单品",
                action_callback=lambda: st.session_state.update({"show_add_form": True})
            )

    except Exception as e:
        show_error_toast(f"加载单品列表失败: {str(e)}")


def show_add_item_form(item_service: ItemService, image_handler, user_id: str) -> None:
    """
    显示添加单品表单

    Args:
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    with st.form("add_item_form", clear_on_submit=True):
        st.subheader("📸 添加新单品")

        col1, col2 = st.columns(2)

        with col1:
            uploaded_file = st.file_uploader(
                "上传图片",
                type=["jpg", "jpeg", "png", "webp"],
                help="支持 JPG、PNG、WEBP 格式"
            )

            category = st.selectbox(
                "分类 *",
                options=[cat.value for cat in ItemCategory],
                format_func=lambda x: ItemCategory.get_display_name(ItemCategory(x))
            )

        with col2:
            season = st.selectbox(
                "季节 *",
                options=[s.value for s in ItemSeason],
                format_func=lambda x: ItemSeason.get_display_name(ItemSeason(x))
            )

            price = st.number_input(
                "价格（可选）",
                min_value=0.0,
                step=10.0,
                format="%.2f"
            )

        col_submit, col_cancel = st.columns(2)

        with col_submit:
            submit = st.form_submit_button("保存", use_container_width=True, type="primary")

        with col_cancel:
            cancel = st.form_submit_button("取消", use_container_width=True)

        if cancel:
            st.session_state.show_add_form = False
            st.rerun()

        if submit:
            if not uploaded_file:
                show_error_toast("请上传图片")
                return

            try:
                # 验证图片
                image_bytes = uploaded_file.read()
                is_valid, error_msg = image_handler.validate_image(image_bytes)

                if not is_valid:
                    show_error_toast(error_msg)
                    return

                # 创建单品对象
                item_id = uuid4()
                item = Item(
                    id=item_id,
                    user_id=UUID(user_id),
                    image_path="",  # 稍后更新
                    category=ItemCategory(category),
                    season=ItemSeason(season),
                    price=Decimal(str(price))
                )

                # 上传图片
                image_path = image_handler.process_and_upload(
                    image_bytes,
                    UUID(user_id),
                    item_id
                )

                if not image_path:
                    show_error_toast("图片上传失败")
                    return

                # 更新图片路径
                item.image_path = image_path

                # 保存到数据库
                created_item = item_service.create(item)

                if created_item:
                    show_success_toast("单品添加成功！")
                    st.session_state.show_add_form = False
                    st.rerun()
                else:
                    show_error_toast("保存失败")

            except Exception as e:
                show_error_toast(f"添加失败: {str(e)}")


def display_items_grid(items: list, item_service: ItemService, image_handler, user_id: str) -> None:
    """
    网格布局显示单品列表

    Args:
        items: 单品列表
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    # 响应式列数（移动端 2 列，桌面端 4 列）
    cols_per_row = 4
    cols = st.columns(cols_per_row)

    for idx, item in enumerate(items):
        col = cols[idx % cols_per_row]

        with col:
            try:
                # 获取图片 URL
                image_url = image_handler.get_public_url(item.image_path, width=300)

                # 显示图片
                st.image(image_url, use_container_width=True)

                # 显示信息
                st.caption(f"**{item.get_category_display()}** · {item.get_season_display()}")

                if item.price > 0:
                    wear_count = item_service.get_wear_count(item.id)
                    cpw = item_service.calculate_cpw(item.id) if wear_count > 0 else 0

                    st.caption(f"💰 ¥{item.price} | 穿着 {wear_count} 次")

                    if cpw > 0:
                        st.caption(f"📊 CPW: ¥{cpw}")

                # 操作按钮
                btn_col1, btn_col2 = st.columns(2)

                with btn_col1:
                    if st.button("📝", key=f"edit_{item.id}", help="编辑", use_container_width=True):
                        st.session_state.editing_item_id = str(item.id)

                with btn_col2:
                    if st.button("🗑️", key=f"delete_{item.id}", help="删除", use_container_width=True):
                        if delete_item(item_service, image_handler, item):
                            st.rerun()

            except Exception as e:
                st.error(f"加载失败: {str(e)}")


def delete_item(item_service: ItemService, image_handler, item: Item) -> bool:
    """
    删除单品

    Args:
        item_service: 单品服务
        image_handler: 图片处理器
        item: 单品对象

    Returns:
        bool: 是否成功删除
    """
    try:
        # 归档单品（软删除）
        archived_item = item_service.archive(item.id)

        if archived_item:
            show_success_toast("单品已归档")
            return True
        else:
            show_error_toast("归档失败")
            return False

    except Exception as e:
        show_error_toast(f"操作失败: {str(e)}")
        return False


if __name__ == "__main__":
    main()
