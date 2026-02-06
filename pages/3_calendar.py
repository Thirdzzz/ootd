"""
穿搭日历页面
记录和查看每日穿搭
"""

import streamlit as st
from datetime import date, datetime, timedelta
from uuid import UUID
import calendar

from src.auth import get_auth_manager
from src.models.log import Log
from src.services.log_service import LogService
from src.services.outfit_service import OutfitService
from src.services.item_service import ItemService
from src.utils.image_handler import get_image_handler
from components.card import (
    render_empty_state,
    show_success_toast,
    show_error_toast,
    show_info_toast
)


# 页面配置
st.set_page_config(
    page_title="穿搭日历 - OOTD",
    page_icon="📅",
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
    log_service = LogService()
    outfit_service = OutfitService()
    item_service = ItemService()
    image_handler = get_image_handler()

    # 页面标题
    st.title("📅 穿搭日历")

    # 月份选择器
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("◀ 上个月", use_container_width=True):
            navigate_month(-1)

    with col2:
        if "current_year" not in st.session_state:
            st.session_state.current_year = date.today().year
        if "current_month" not in st.session_state:
            st.session_state.current_month = date.today().month

        st.markdown(
            f"<h3 style='text-align: center;'>{st.session_state.current_year}年 {st.session_state.current_month}月</h3>",
            unsafe_allow_html=True
        )

    with col3:
        if st.button("下个月 ▶", use_container_width=True):
            navigate_month(1)

    st.markdown("---")

    # 获取日历数据
    try:
        calendar_data = log_service.get_calendar_data(
            UUID(user["id"]),
            st.session_state.current_year,
            st.session_state.current_month
        )

        # 显示日历
        display_calendar(
            st.session_state.current_year,
            st.session_state.current_month,
            calendar_data,
            log_service,
            outfit_service,
            item_service,
            image_handler,
            user["id"]
        )

    except Exception as e:
        show_error_toast(f"加载日历失败: {str(e)}")


def navigate_month(delta: int) -> None:
    """
    导航到上/下个月

    Args:
        delta: 月份变化量（-1 或 1）
    """
    current_date = date(st.session_state.current_year, st.session_state.current_month, 1)

    if delta > 0:
        # 下个月
        if st.session_state.current_month == 12:
            st.session_state.current_year += 1
            st.session_state.current_month = 1
        else:
            st.session_state.current_month += 1
    else:
        # 上个月
        if st.session_state.current_month == 1:
            st.session_state.current_year -= 1
            st.session_state.current_month = 12
        else:
            st.session_state.current_month -= 1

    st.rerun()


def display_calendar(
    year: int,
    month: int,
    calendar_data: dict,
    log_service: LogService,
    outfit_service: OutfitService,
    item_service: ItemService,
    image_handler,
    user_id: str
) -> None:
    """
    显示日历网格

    Args:
        year: 年份
        month: 月份
        calendar_data: 日历数据（日期 -> 组合 ID）
        log_service: 日志服务
        outfit_service: 组合服务
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    # 获取月份信息
    cal = calendar.monthcalendar(year, month)
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    # 显示星期标题
    cols = st.columns(7)
    for idx, weekday in enumerate(weekdays):
        with cols[idx]:
            st.markdown(f"<div style='text-align: center; font-weight: bold;'>{weekday}</div>", unsafe_allow_html=True)

    # 显示日期网格
    for week in cal:
        cols = st.columns(7)

        for idx, day in enumerate(week):
            with cols[idx]:
                if day == 0:
                    # 空白日期
                    st.markdown("<div style='height: 100px;'></div>", unsafe_allow_html=True)
                else:
                    # 有效日期
                    display_calendar_cell(
                        date(year, month, day),
                        calendar_data,
                        log_service,
                        outfit_service,
                        item_service,
                        image_handler,
                        user_id
                    )


def display_calendar_cell(
    cell_date: date,
    calendar_data: dict,
    log_service: LogService,
    outfit_service: OutfitService,
    item_service: ItemService,
    image_handler,
    user_id: str
) -> None:
    """
    显示日历单元格

    Args:
        cell_date: 单元格日期
        calendar_data: 日历数据
        log_service: 日志服务
        outfit_service: 组合服务
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    is_today = cell_date == date.today()
    is_past = cell_date < date.today()

    # 单元格容器
    with st.container():
        # 日期标题
        date_style = "font-weight: bold; color: #D4AF37;" if is_today else ""
        st.markdown(f"<div style='text-align: center; {date_style}'>{cell_date.day}</div>", unsafe_allow_html=True)

        # 检查是否有日志
        date_str = cell_date.isoformat()
        has_log = date_str in calendar_data

        if has_log:
            # 显示已有的穿搭
            outfit_id = calendar_data[date_str]

            try:
                outfit = outfit_service.get_by_id(outfit_id)

                if outfit and outfit.item_ids:
                    # 显示第一件单品的缩略图
                    first_item = item_service.get_by_id(outfit.item_ids[0])

                    if first_item:
                        image_url = image_handler.get_public_url(first_item.image_path, width=80)
                        st.image(image_url, use_container_width=True)

                    st.caption(f"{outfit.get_rating_stars()}")

                    # 查看详情按钮
                    if st.button("👀", key=f"view_{date_str}", use_container_width=True, help="查看详情"):
                        st.session_state.viewing_date = date_str
                        st.session_state.viewing_outfit_id = str(outfit_id)

            except Exception:
                st.caption("加载失败")

        else:
            # 显示添加按钮
            st.markdown("<div style='height: 60px;'></div>", unsafe_allow_html=True)

            if st.button("➕", key=f"add_{date_str}", use_container_width=True, help="添加穿搭"):
                st.session_state.adding_log_date = date_str
                show_add_log_dialog(
                    cell_date,
                    log_service,
                    outfit_service,
                    item_service,
                    image_handler,
                    user_id
                )


def show_add_log_dialog(
    log_date: date,
    log_service: LogService,
    outfit_service: OutfitService,
    item_service: ItemService,
    image_handler,
    user_id: str
) -> None:
    """
    显示添加日志对话框

    Args:
        log_date: 日志日期
        log_service: 日志服务
        outfit_service: 组合服务
        item_service: 单品服务
        image_handler: 图片处理器
        user_id: 用户 ID
    """
    st.markdown("---")

    with st.form("add_log_form"):
        st.subheader(f"为 {log_date.strftime('%Y年%m月%d日')} 添加穿搭")

        # 获取所有组合
        try:
            outfits = outfit_service.get_by_user(UUID(user_id))

            if not outfits:
                st.warning("您还没有创建任何组合，请先前往搭配实验室创建组合")
                st.form_submit_button("关闭", use_container_width=True)
                return

            # 选择组合
            outfit_options = {str(outfit.id): outfit.get_display_name() for outfit in outfits}
            selected_outfit_id = st.selectbox(
                "选择组合",
                options=list(outfit_options.keys()),
                format_func=lambda x: outfit_options[x]
            )

            # 显示预览
            if selected_outfit_id:
                selected_outfit = next((o for o in outfits if str(o.id) == selected_outfit_id), None)

                if selected_outfit and selected_outfit.item_ids:
                    st.write("**预览**:")
                    cols = st.columns(min(4, len(selected_outfit.item_ids)))

                    for idx, item_id in enumerate(selected_outfit.item_ids):
                        with cols[idx]:
                            try:
                                item = item_service.get_by_id(item_id)
                                if item:
                                    image_url = image_handler.get_public_url(item.image_path, width=100)
                                    st.image(image_url, use_container_width=True)
                            except Exception:
                                pass

            col_submit, col_cancel = st.columns(2)

            with col_submit:
                submit = st.form_submit_button("保存", use_container_width=True, type="primary")

            with col_cancel:
                cancel = st.form_submit_button("取消", use_container_width=True)

            if cancel:
                if "adding_log_date" in st.session_state:
                    del st.session_state.adding_log_date
                st.rerun()

            if submit and selected_outfit_id:
                try:
                    # 创建日志
                    log = Log(
                        user_id=UUID(user_id),
                        outfit_id=UUID(selected_outfit_id),
                        log_date=log_date
                    )

                    created_log = log_service.create(log)

                    if created_log:
                        show_success_toast("穿搭记录已添加！")
                        if "adding_log_date" in st.session_state:
                            del st.session_state.adding_log_date
                        st.rerun()
                    else:
                        show_error_toast("添加失败")

                except Exception as e:
                    show_error_toast(f"添加失败: {str(e)}")

        except Exception as e:
            st.error(f"加载组合失败: {str(e)}")
            st.form_submit_button("关闭", use_container_width=True)


if __name__ == "__main__":
    main()
