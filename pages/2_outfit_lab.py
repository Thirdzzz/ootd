"""
搭配实验室页面
创建和管理穿搭组合
"""

import streamlit as st
from uuid import UUID, uuid4
from typing import List

from src.auth import get_auth_manager
from src.models.outfit import Outfit
from src.models.item import Item
from src.services.outfit_service import OutfitService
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
    page_title="搭配实验室 - OOTD",
    page_icon="✨",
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
    outfit_service = OutfitService()
    item_service = ItemService()
    image_handler = get_image_handler()

    # 页面标题
    st.title("✨ 搭配实验室")

    # Tab 切换
    tab1, tab2 = st.tabs(["📝 创建新组合", "👀 我的组合"])

    with tab1:
        show_create_outfit_tab(outfit_service, item_service, image_handler, user["id"])

    with tab2:
        show_my_outfits_tab(outfit_service, item_service, image_handler, user["id"])


def show_create_outfit_tab(
    outfit_service: OutfitService,
    item_service: ItemService,
    image_handler,
    user_id: str
) -> None:
    """
    创建组合标签页

    Args:
        outfit_service: 组合服务
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    st.markdown("### 从单品库中选择单品，创建您的穿搭组合")

    # 初始化 session state
    if "selected_items" not in st.session_state:
        st.session_state.selected_items = []

    # 左侧：单品选择区
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("#### 📦 单品库")

        # 筛选栏
        filters = render_filter_bar(show_category=True, show_season=True, show_status=False)

        # 获取单品列表
        try:
            items = item_service.get_by_user(
                user_id=UUID(user_id),
                category=filters.get("category"),
                season=filters.get("season"),
                status=None
            )

            if items:
                # 网格显示单品
                cols_per_row = 3
                cols = st.columns(cols_per_row)

                for idx, item in enumerate(items):
                    col = cols[idx % cols_per_row]

                    with col:
                        try:
                            image_url = image_handler.get_public_url(item.image_path, width=200)
                            st.image(image_url, use_container_width=True)
                            st.caption(f"{item.get_category_display()}")

                            is_selected = str(item.id) in st.session_state.selected_items

                            if is_selected:
                                if st.button("✓ 已选", key=f"deselect_{item.id}", use_container_width=True):
                                    st.session_state.selected_items.remove(str(item.id))
                                    st.rerun()
                            else:
                                if st.button("+ 选择", key=f"select_{item.id}", use_container_width=True):
                                    st.session_state.selected_items.append(str(item.id))
                                    st.rerun()

                        except Exception as e:
                            st.error(f"加载失败")

            else:
                render_empty_state(
                    icon="🛍️",
                    message="您还没有单品，请先添加单品"
                )

        except Exception as e:
            show_error_toast(f"加载失败: {str(e)}")

    with col2:
        st.markdown("#### ✨ 当前组合")

        selected_count = len(st.session_state.selected_items)

        if selected_count == 0:
            st.info("👈 从左侧选择单品来创建组合")
        else:
            st.success(f"已选择 {selected_count} 件单品")

            # 显示已选单品的缩略图
            for item_id_str in st.session_state.selected_items:
                try:
                    item = item_service.get_by_id(UUID(item_id_str))
                    if item:
                        image_url = image_handler.get_public_url(item.image_path, width=100)
                        col_img, col_text = st.columns([1, 2])

                        with col_img:
                            st.image(image_url)

                        with col_text:
                            st.caption(item.get_category_display())

                except Exception:
                    pass

            st.markdown("---")

            # 组合信息表单
            with st.form("create_outfit_form"):
                name = st.text_input("组合名称（可选）", placeholder="例如：周末休闲风")

                rating = st.slider("满意度评分", 1, 5, 5)

                note = st.text_area("备注（可选）", placeholder="记录穿搭心得...")

                col_submit, col_clear = st.columns(2)

                with col_submit:
                    submit = st.form_submit_button("💾 保存组合", use_container_width=True, type="primary")

                with col_clear:
                    clear = st.form_submit_button("🗑️ 清空", use_container_width=True)

                if clear:
                    st.session_state.selected_items = []
                    st.rerun()

                if submit:
                    if selected_count == 0:
                        show_error_toast("请至少选择一件单品")
                    else:
                        try:
                            # 创建组合
                            outfit = Outfit(
                                user_id=UUID(user_id),
                                name=name if name else None,
                                rating=rating,
                                note=note if note else None,
                                item_ids=[UUID(item_id) for item_id in st.session_state.selected_items]
                            )

                            created_outfit = outfit_service.create(outfit)

                            if created_outfit:
                                show_success_toast("组合创建成功！")
                                st.session_state.selected_items = []
                                st.rerun()
                            else:
                                show_error_toast("创建失败")

                        except Exception as e:
                            show_error_toast(f"创建失败: {str(e)}")


def show_my_outfits_tab(
    outfit_service: OutfitService,
    item_service: ItemService,
    image_handler,
    user_id: str
) -> None:
    """
    我的组合标签页

    Args:
        outfit_service: 组合服务
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    st.markdown("### 查看和管理您的所有组合")

    try:
        outfits = outfit_service.get_by_user(UUID(user_id))

        st.caption(f"共有 {len(outfits)} 个组合")

        if outfits:
            for outfit in outfits:
                with st.expander(f"{outfit.get_display_name()} {outfit.get_rating_stars()}"):
                    # 显示组合信息
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        if outfit.note:
                            st.write(f"**备注**: {outfit.note}")

                        st.write(f"**包含单品**: {outfit.item_count()} 件")

                        # 显示单品图片
                        if outfit.item_ids:
                            cols = st.columns(min(4, len(outfit.item_ids)))

                            for idx, item_id in enumerate(outfit.item_ids):
                                with cols[idx % len(cols)]:
                                    try:
                                        item = item_service.get_by_id(item_id)
                                        if item:
                                            image_url = image_handler.get_public_url(item.image_path, width=150)
                                            st.image(image_url, use_container_width=True)
                                            st.caption(item.get_category_display())
                                    except Exception:
                                        st.caption("加载失败")

                    with col2:
                        # 操作按钮
                        if st.button("🗑️ 删除", key=f"delete_outfit_{outfit.id}", use_container_width=True):
                            if delete_outfit(outfit_service, outfit):
                                st.rerun()

        else:
            render_empty_state(
                icon="✨",
                message="您还没有创建任何组合",
                action_text="创建第一个组合",
                action_callback=lambda: None
            )

    except Exception as e:
        show_error_toast(f"加载失败: {str(e)}")


def delete_outfit(outfit_service: OutfitService, outfit: Outfit) -> bool:
    """
    删除组合

    Args:
        outfit_service: 组合服务
        outfit: 组合对象

    Returns:
        bool: 是否成功删除
    """
    try:
        if outfit_service.delete(outfit.id):
            show_success_toast("组合已删除")
            return True
        else:
            show_error_toast("删除失败")
            return False

    except Exception as e:
        show_error_toast(f"操作失败: {str(e)}")
        return False


if __name__ == "__main__":
    main()
