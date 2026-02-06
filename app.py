"""
OOTD Private Manager - 主入口
衣橱数字化管理工具
"""

import streamlit as st
from src.auth import get_auth_manager


# 页面配置
st.set_page_config(
    page_title="OOTD Private Manager",
    page_icon="👗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义样式
st.markdown("""
<style>
    /* 主色调 */
    :root {
        --primary-color: #F5E6E8;
        --accent-color: #D4AF37;
    }

    /* 卡片样式 */
    .stButton button {
        border-radius: 8px;
        font-weight: 500;
    }

    /* 图片容器 */
    .stImage {
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }

    /* 标题样式 */
    h1 {
        color: #333;
        font-weight: 600;
    }

    h2, h3 {
        color: #555;
    }

    /* 空状态样式 */
    .empty-state {
        text-align: center;
        padding: 60px 20px;
        color: #888;
    }
</style>
""", unsafe_allow_html=True)


def main() -> None:
    """主函数"""
    # 获取鉴权管理器
    auth = get_auth_manager()

    # 验证用户登录
    user = auth.require_auth()

    if not user:
        # 未登录，显示登录页面（已在 require_auth 中处理）
        return

    # 已登录，显示主界面
    show_sidebar(user)
    show_home_page(user)


def show_sidebar(user: dict) -> None:
    """
    显示侧边栏

    Args:
        user: 用户信息字典
    """
    with st.sidebar:
        st.title("👗 OOTD Manager")

        # 用户信息
        st.markdown("---")
        st.write(f"👤 {user.get('email', 'User')}")

        # 导航菜单
        st.markdown("---")
        st.page_link("app.py", label="🏠 首页", icon="🏠")
        st.page_link("pages/1_closet.py", label="👗 我的衣橱", icon="👗")
        st.page_link("pages/2_outfit_lab.py", label="✨ 搭配实验室", icon="✨")
        st.page_link("pages/3_calendar.py", label="📅 穿搭日历", icon="📅")

        # 登出按钮
        st.markdown("---")
        if st.button("🚪 登出", use_container_width=True):
            auth = get_auth_manager()
            if auth.logout():
                st.rerun()


def show_home_page(user: dict) -> None:
    """
    显示首页

    Args:
        user: 用户信息字典
    """
    st.title("🏠 欢迎回来")

    st.markdown("""
    ### 这是您的私人衣橱管理工具

    通过数字化管理，让穿搭决策变得简单高效。

    #### 🚀 快速开始

    - **👗 我的衣橱**: 拍照录入您的单品，建立数字衣橱
    - **✨ 搭配实验室**: 创建和保存您喜欢的穿搭组合
    - **📅 穿搭日历**: 记录每日穿搭，预约未来搭配

    #### 📊 数据洞察（即将推出）

    - 单品穿着频次统计
    - CPW (单次穿着成本) 计算
    - 冷宫提醒：找出很久没穿的衣服

    ---

    从左侧菜单开始您的衣橱管理之旅吧！
    """)

    # 显示快捷入口
    st.markdown("### 快捷入口")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("👗 **我的衣橱**\n\n管理您的所有单品")
        if st.button("进入衣橱", key="goto_closet", use_container_width=True):
            st.switch_page("pages/1_closet.py")

    with col2:
        st.info("✨ **搭配实验室**\n\n创建精彩的穿搭组合")
        if st.button("开始搭配", key="goto_outfit", use_container_width=True):
            st.switch_page("pages/2_outfit_lab.py")

    with col3:
        st.info("📅 **穿搭日历**\n\n记录和规划您的穿搭")
        if st.button("查看日历", key="goto_calendar", use_container_width=True):
            st.switch_page("pages/3_calendar.py")


if __name__ == "__main__":
    main()
