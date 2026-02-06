"""
用户鉴权模块
处理用户登录、登出和会话状态管理
"""

from typing import Optional, Dict, Any
import streamlit as st
from supabase import Client
from gotrue.errors import AuthApiError

from src.config import get_supabase


class AuthManager:
    """用户鉴权管理器"""

    SESSION_KEY = "user_session"
    USER_KEY = "user_info"

    def __init__(self) -> None:
        """初始化鉴权管理器"""
        self.client: Client = get_supabase()

    def login(self, email: str, password: str) -> bool:
        """
        用户登录

        Args:
            email: 用户邮箱
            password: 用户密码

        Returns:
            bool: 登录是否成功

        Raises:
            AuthApiError: 当登录失败时
        """
        try:
            response = self.client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            if response.user:
                # 保存会话信息到 Streamlit session state
                st.session_state[self.SESSION_KEY] = response.session
                st.session_state[self.USER_KEY] = {
                    "id": response.user.id,
                    "email": response.user.email,
                    "created_at": response.user.created_at
                }
                return True

            return False

        except AuthApiError as e:
            raise AuthApiError(f"登录失败: {str(e)}")

    def signup(self, email: str, password: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        用户注册

        Args:
            email: 用户邮箱
            password: 用户密码
            metadata: 可选的用户元数据（如昵称）

        Returns:
            bool: 注册是否成功

        Raises:
            AuthApiError: 当注册失败时
        """
        try:
            options = {}
            if metadata:
                options["data"] = metadata

            response = self.client.auth.sign_up({
                "email": email,
                "password": password,
                "options": options
            })

            if response.user:
                return True

            return False

        except AuthApiError as e:
            raise AuthApiError(f"注册失败: {str(e)}")

    def logout(self) -> bool:
        """
        用户登出

        Returns:
            bool: 登出是否成功
        """
        try:
            self.client.auth.sign_out()

            # 清除 session state
            if self.SESSION_KEY in st.session_state:
                del st.session_state[self.SESSION_KEY]
            if self.USER_KEY in st.session_state:
                del st.session_state[self.USER_KEY]

            return True

        except Exception as e:
            st.error(f"登出失败: {str(e)}")
            return False

    def is_authenticated(self) -> bool:
        """
        检查用户是否已登录

        Returns:
            bool: 用户是否已登录
        """
        return self.SESSION_KEY in st.session_state and st.session_state[self.SESSION_KEY] is not None

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """
        获取当前登录用户信息

        Returns:
            Optional[Dict[str, Any]]: 用户信息字典，未登录则返回 None
        """
        if self.is_authenticated():
            return st.session_state.get(self.USER_KEY)
        return None

    def get_user_id(self) -> Optional[str]:
        """
        获取当前用户 ID

        Returns:
            Optional[str]: 用户 ID，未登录则返回 None
        """
        user = self.get_current_user()
        return user["id"] if user else None

    def require_auth(self) -> Optional[Dict[str, Any]]:
        """
        要求用户必须已登录，否则显示登录界面

        Returns:
            Optional[Dict[str, Any]]: 用户信息，如果未登录则返回 None 并显示登录界面
        """
        if not self.is_authenticated():
            self._show_login_page()
            return None
        return self.get_current_user()

    def _show_login_page(self) -> None:
        """显示登录页面"""
        st.title("🔐 OOTD Private Manager")
        st.markdown("### 欢迎回来！请登录您的账户")

        tab1, tab2 = st.tabs(["登录", "注册"])

        with tab1:
            self._show_login_form()

        with tab2:
            self._show_signup_form()

    def _show_login_form(self) -> None:
        """显示登录表单"""
        with st.form("login_form"):
            email = st.text_input("邮箱", placeholder="your@email.com")
            password = st.text_input("密码", type="password")
            submit = st.form_submit_button("登录", use_container_width=True)

            if submit:
                if not email or not password:
                    st.error("请填写邮箱和密码")
                    return

                try:
                    if self.login(email, password):
                        st.success("登录成功！")
                        st.rerun()
                    else:
                        st.error("登录失败，请检查邮箱和密码")
                except AuthApiError as e:
                    st.error(str(e))

    def _show_signup_form(self) -> None:
        """显示注册表单"""
        with st.form("signup_form"):
            email = st.text_input("邮箱", placeholder="your@email.com", key="signup_email")
            password = st.text_input("密码", type="password", key="signup_password")
            password_confirm = st.text_input("确认密码", type="password")
            nickname = st.text_input("昵称（可选）", placeholder="您的名字")
            submit = st.form_submit_button("注册", use_container_width=True)

            if submit:
                if not email or not password:
                    st.error("请填写邮箱和密码")
                    return

                if password != password_confirm:
                    st.error("两次输入的密码不一致")
                    return

                if len(password) < 6:
                    st.error("密码长度至少为 6 个字符")
                    return

                try:
                    metadata = {"nickname": nickname} if nickname else None
                    if self.signup(email, password, metadata):
                        st.success("注册成功！请查收验证邮件（如已启用邮箱验证）")
                        st.info("注册完成后，请切换到「登录」标签进行登录")
                    else:
                        st.error("注册失败，请稍后重试")
                except AuthApiError as e:
                    st.error(str(e))


# 导出便捷函数
def get_auth_manager() -> AuthManager:
    """
    获取鉴权管理器实例

    Returns:
        AuthManager: 鉴权管理器实例
    """
    if "auth_manager" not in st.session_state:
        st.session_state.auth_manager = AuthManager()
    return st.session_state.auth_manager
