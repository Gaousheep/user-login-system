"""
认证模块
处理用户注册、登录、权限管理等功能
"""

from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime

from .config import config
from .database import db
from .models import User, LoginLog
from .utils import (
    password_hasher,
    validator,
    logger,
    require_login,
    require_admin
)


class AuthenticationError(Exception):
    """认证错误异常"""
    pass


class AuthManager:
    """
    认证管理器

    提供用户注册、登录、权限管理等功能

    Usage:
        auth = AuthManager()

        # 注册
        success = auth.register("username", "password", "email@example.com")

        # 登录
        if auth.login("username", "password"):
            print(f"欢迎, {auth.current_user.username}")

        # 获取用户信息
        user_info = auth.get_user_info()
    """

    def __init__(self):
        """初始化认证管理器"""
        self.current_user: Optional[User] = None
        self._init_admin_user()

    def _init_admin_user(self):
        """初始化管理员账户"""
        admin_exists = db.find_one("users", {"username": config.admin_username})

        if not admin_exists:
            admin_password = password_hasher.hash(config.admin_default_password)
            db.insert("users", {
                "username": config.admin_username,
                "password": admin_password,
                "email": config.admin_email,
                "is_admin": 1,
                "is_active": 1,
            })
            logger.info(f"管理员账户已创建: {config.admin_username}")
            print(f"✅ 管理员账户已创建")
            print(f"   用户名: {config.admin_username}")
            print(f"   密码: {config.admin_default_password}")
            print(f"   ⚠️  请尽快修改默认密码！")

    def register(
            self,
            username: str,
            password: str,
            email: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        用户注册

        Args:
            username: 用户名
            password: 密码
            email: 邮箱（可选）

        Returns:
            (成功与否, 消息)
        """
        # 验证输入
        valid, msg = validator.validate_username(username)
        if not valid:
            return False, msg

        valid, msg = validator.validate_password(password)
        if not valid:
            return False, msg

        valid, msg = validator.validate_email(email)
        if not valid:
            return False, msg

        # 检查用户名是否已存在
        if db.find_one("users", {"username": username}):
            return False, "用户名已存在"

        # 检查邮箱是否已存在
        if email and db.find_one("users", {"email": email}):
            return False, "邮箱已被注册"

        # 创建用户
        try:
            hashed_password = password_hasher.hash(password)
            user_data = {
                "username": username,
                "password": hashed_password,
                "email": email,
                "is_admin": 0,
                "is_active": 1,
            }
            db.insert("users", user_data)
            logger.info(f"新用户注册: {username}")
            return True, "注册成功！"

        except Exception as e:
            logger.error(f"注册失败: {e}")
            return False, f"注册失败: {str(e)}"

    def login(self, username: str, password: str) -> Tuple[bool, str]:
        """
        用户登录

        Args:
            username: 用户名
            password: 密码

        Returns:
            (成功与否, 消息)
        """
        if not username or not password:
            self._log_login(username, "failed", "用户名或密码为空")
            return False, "用户名和密码不能为空"

        # 查询用户
        user_data = db.find_one("users", {"username": username})

        if not user_data:
            self._log_login(username, "failed", "用户名不存在")
            return False, "用户名不存在"

        # 检查账户状态
        if not user_data.get("is_active"):
            self._log_login(username, "failed", "账户已禁用", user_data.get("id"))
            return False, "账户已被禁用，请联系管理员"

        # 验证密码
        if not password_hasher.verify(password, user_data["password"]):
            self._log_login(username, "failed", "密码错误", user_data.get("id"))
            return False, "密码错误"

        # 登录成功
        self.current_user = User.from_dict(user_data)

        # 更新最后登录时间
        db.update(
            "users",
            {"last_login": datetime.now()},
            {"id": self.current_user.id}
        )

        self._log_login(username, "success", user_id=self.current_user.id)
        logger.info(f"用户登录成功: {username}")

        return True, f"登录成功！欢迎回来，{self.current_user.role} {username}"

    def _log_login(
            self,
            username: str,
            status: str,
            fail_reason: str = None,
            user_id: int = None
    ):
        """记录登录日志"""
        try:
            db.insert("login_logs", {
                "user_id": user_id,
                "username": username,
                "status": status,
                "fail_reason": fail_reason,
            })
        except Exception as e:
            logger.error(f"记录登录日志失败: {e}")

    def logout(self) -> str:
        """
        用户登出

        Returns:
            消息
        """
        if self.current_user:
            username = self.current_user.username
            self.current_user = None
            logger.info(f"用户登出: {username}")
            return f"再见，{username}！"
        return "当前没有用户登录"

    @require_login
    def get_user_info(self, username: str = None) -> Optional[Dict[str, Any]]:
        """
        获取用户信息

        Args:
            username: 要查询的用户名（管理员可指定，普通用户只能查自己）

        Returns:
            用户信息字典
        """
        # 权限控制
        if not self.current_user.is_admin:
            username = self.current_user.username
        elif not username:
            username = self.current_user.username

        user_data = db.find_one("users", {"username": username})

        if not user_data:
            print(f"❌ 用户 {username} 不存在")
            return None

        user = User.from_dict(user_data)
        return user.to_dict()

    @require_admin
    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        获取所有用户列表（仅管理员）

        Returns:
            用户列表
        """
        users_data = db.find_all("users", order_by="id ASC")
        return [User.from_dict(u).to_dict() for u in users_data]

    @require_admin
    def modify_user(
            self,
            username: str,
            new_data: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        修改用户信息（仅管理员）

        Args:
            username: 要修改的用户名
            new_data: 新数据字典，支持的字段：
                      - username: 新用户名
                      - password: 新密码
                      - email: 新邮箱
                      - is_active: 是否激活

        Returns:
            (成功与否, 消息)
        """
        # 检查用户是否存在
        user_data = db.find_one("users", {"username": username})
        if not user_data:
            return False, f"用户 {username} 不存在"

        update_data = {}

        # 处理用户名修改
        if "username" in new_data and new_data["username"]:
            new_username = new_data["username"]
            valid, msg = validator.validate_username(new_username)
            if not valid:
                return False, msg
            if new_username != username and db.find_one("users", {"username": new_username}):
                return False, f"用户名 {new_username} 已存在"
            update_data["username"] = new_username

        # 处理密码修改
        if "password" in new_data and new_data["password"]:
            valid, msg = validator.validate_password(new_data["password"])
            if not valid:
                return False, msg
            update_data["password"] = password_hasher.hash(new_data["password"])

        # 处理邮箱修改
        if "email" in new_data and new_data["email"]:
            valid, msg = validator.validate_email(new_data["email"])
            if not valid:
                return False, msg
            existing = db.find_one("users", {"email": new_data["email"]})
            if existing and existing["username"] != username:
                return False, f"邮箱 {new_data['email']} 已被使用"
            update_data["email"] = new_data["email"]

        # 处理激活状态修改
        if "is_active" in new_data:
            update_data["is_active"] = 1 if new_data["is_active"] else 0

        if not update_data:
            return False, "没有要更新的内容"

        # 执行更新
        db.update("users", update_data, {"username": username})
        logger.info(f"用户信息已修改: {username}")
        return True, f"用户 {username} 的信息已更新"

    @require_admin
    def delete_user(self, username: str) -> Tuple[bool, str]:
        """
        删除用户（仅管理员）

        Args:
            username: 要删除的用户名

        Returns:
            (成功与否, 消息)
        """
        # 防止删除管理员账户
        if username == config.admin_username:
            return False, "不能删除系统管理员账户"

        # 检查用户是否存在
        if not db.find_one("users", {"username": username}):
            return False, f"用户 {username} 不存在"

        # 执行删除
        db.delete("users", {"username": username})
        logger.info(f"用户已删除: {username}")
        return True, f"用户 {username} 已删除"

    @require_login
    def change_password(
            self,
            old_password: str,
            new_password: str
    ) -> Tuple[bool, str]:
        """
        修改当前用户密码

        Args:
            old_password: 旧密码
            new_password: 新密码

        Returns:
            (成功与否, 消息)
        """
        # 验证旧密码
        user_data = db.find_one("users", {"username": self.current_user.username})
        if not password_hasher.verify(old_password, user_data["password"]):
            return False, "当前密码错误"

        # 验证新密码
        valid, msg = validator.validate_password(new_password)
        if not valid:
            return False, msg

        # 更新密码
        new_hash = password_hasher.hash(new_password)
        db.update(
            "users",
            {"password": new_hash},
            {"username": self.current_user.username}
        )

        logger.info(f"用户修改密码: {self.current_user.username}")
        return True, "密码修改成功"

    @require_admin
    def get_user_stats(self) -> Dict[str, Any]:
        """
        获取用户统计信息（仅管理员）

        Returns:
            统计信息字典
        """
        total = db.count("users")
        admins = db.count("users", {"is_admin": 1})
        active = db.count("users", {"is_active": 1})

        return {
            "total_users": total,
            "admin_users": admins,
            "normal_users": total - admins,
            "active_users": active,
            "inactive_users": total - active,
        }

    @require_admin
    def search_users(self, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索用户（仅管理员）

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的用户列表
        """
        sql = """
            SELECT * FROM users 
            WHERE username LIKE %s OR email LIKE %s
            ORDER BY id ASC
        """
        like_keyword = f"%{keyword}%"
        results = db.execute(sql, (like_keyword, like_keyword), fetch="all")
        return [User.from_dict(u).to_dict() for u in results] if results else []

    @require_admin
    def get_login_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取登录日志（仅管理员）

        Args:
            limit: 返回条数限制

        Returns:
            登录日志列表
        """
        logs = db.find_all("login_logs", order_by="login_time DESC", limit=limit)
        return [LoginLog(**log).to_dict() for log in logs] if logs else []


# 创建默认认证管理器实例
auth = AuthManager()