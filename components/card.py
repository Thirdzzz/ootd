"""
可复用的 UI 组件
"""

import streamlit as st
from typing import Optional, Callable
from uuid import UUID

from src.models.item import Item
from src.models.outfit import Outfit
from src.utils.image_handler import get_image_handler


def render_item_card(
    item: Item,
    image_url: str,
    on_click: Optional[Callable[[UUID], None]] = None,
    show_details: bool = True,
    col_width: int = 1
) -> None:
    """
    渲染单品卡片

    Args:
        item: 单品对象
        image_url: 图片 URL
        on_click: 点击回调函数
        show_details: 是否显示详情
        col_width: 列宽
    """
    with st.container():
        st.image(image_url, use_container_width=True)

        if show_details:
            st.caption(f"**{item.get_category_display()}** · {item.get_season_display()}")

            if item.price > 0:
                st.caption(f"💰 ¥{item.price}")

            st.caption(f"🏷️ {item.get_status_display()}")

        if on_click:
            if st.button("选择", key=f"select_{item.id}", use_container_width=True):
                on_click(item.id)


def render_outfit_card(
    outfit: Outfit,
    on_click: Optional[Callable[[UUID], None]] = None,
    show_rating: bool = True
) -> None:
    """
    渲染组合卡片

    Args:
        outfit: 组合对象
        on_click: 点击回调函数
        show_rating: 是否显示评分
    """
    with st.container():
        st.subheader(outfit.get_display_name())

        if show_rating and outfit.rating:
            st.write(outfit.get_rating_stars())

        if outfit.note:
            st.caption(outfit.note)

        st.caption(f"包含 {outfit.item_count()} 件单品")

        if on_click:
            if st.button("查看详情", key=f"view_{outfit.id}", use_container_width=True):
                on_click(outfit.id)


def render_empty_state(
    icon: str = "📦",
    message: str = "暂无数据",
    action_text: Optional[str] = None,
    action_callback: Optional[Callable[[], None]] = None
) -> None:
    """
    渲染空状态

    Args:
        icon: 图标表情
        message: 提示信息
        action_text: 操作按钮文本
        action_callback: 操作按钮回调
    """
    st.markdown(
        f"""
        <div style="text-align: center; padding: 60px 20px;">
            <h1>{icon}</h1>
            <p style="color: #888; font-size: 18px;">{message}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if action_text and action_callback:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button(action_text, use_container_width=True):
                action_callback()


def render_filter_bar(
    show_category: bool = True,
    show_season: bool = True,
    show_status: bool = False
) -> dict:
    """
    渲染筛选栏

    Args:
        show_category: 是否显示分类筛选
        show_season: 是否显示季节筛选
        show_status: 是否显示状态筛选

    Returns:
        dict: 筛选条件字典
    """
    from src.models.item import ItemCategory, ItemSeason, ItemStatus

    filters = {}

    cols = st.columns(3)

    if show_category:
        with cols[0]:
            category_options = ["全部"] + [cat.value for cat in ItemCategory]
            category_display = {
                "全部": "全部",
                "top": "上装",
                "bottom": "下装",
                "dress": "连衣裙",
                "shoes": "鞋履",
                "accessory": "配饰",
                "bag": "包袋"
            }
            selected_category = st.selectbox(
                "分类",
                options=category_options,
                format_func=lambda x: category_display.get(x, x)
            )
            if selected_category != "全部":
                filters["category"] = ItemCategory(selected_category)

    if show_season:
        with cols[1]:
            season_options = ["全部"] + [s.value for s in ItemSeason]
            season_display = {
                "全部": "全部",
                "spring": "春季",
                "summer": "夏季",
                "autumn": "秋季",
                "winter": "冬季",
                "all_season": "四季通用"
            }
            selected_season = st.selectbox(
                "季节",
                options=season_options,
                format_func=lambda x: season_display.get(x, x)
            )
            if selected_season != "全部":
                filters["season"] = ItemSeason(selected_season)

    if show_status:
        with cols[2]:
            status_options = ["全部"] + [s.value for s in ItemStatus]
            status_display = {
                "全部": "全部",
                "active": "在库",
                "washing": "洗涤中",
                "archived": "已清理"
            }
            selected_status = st.selectbox(
                "状态",
                options=status_options,
                format_func=lambda x: status_display.get(x, x)
            )
            if selected_status != "全部":
                filters["status"] = ItemStatus(selected_status)

    return filters


def show_success_toast(message: str) -> None:
    """显示成功提示"""
    st.success(f"✅ {message}")


def show_error_toast(message: str) -> None:
    """显示错误提示"""
    st.error(f"❌ {message}")


def show_info_toast(message: str) -> None:
    """显示信息提示"""
    st.info(f"ℹ️ {message}")
