"""
工具函数模块
包含加密、验证等通用功能
"""

import re
import hashlib
import secrets
from typing import Optional, Tuple
from datetime import datetime
from functools import wraps

from .config import config


class PasswordHasher:
    """密码哈希处理器"""

    def __init__(self, salt: str = None, algorithm: str = "sha256"):
        self.salt = salt or config.security.password_salt
        self.algorithm = algorithm

    def hash(self, password: str) -> str:
        """
        对密码进行哈希处理

        Args:
            password: 原始密码

        Returns:
            哈希后的密码字符串
        """
        salted = f"{password}{self.salt}"
        hasher = hashlib.new(self.algorithm)
        hasher.update(salted.encode("utf-8"))
        return hasher.hexdigest()

    def verify(self, password: str, hashed: str) -> bool:
        """
        验证密码是否匹配

        Args:
            password: 原始密码
            hashed: 存储的哈希值

        Returns:
            是否匹配
        """
        return self.hash(password) == hashed

    @staticmethod
    def generate_salt(length: int = 32) -> str:
        """生成随机盐值"""
        return secrets.token_hex(length)


class Validator:
    """输入验证器"""

    # 预编译正则表达式（提高性能）
    USERNAME_PATTERN = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*$")
    EMAIL_PATTERN = re.compile(
        r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    )

    @classmethod
    def validate_username(cls, username: str) -> Tuple[bool, str]:
        """
        验证用户名

        Args:
            username: 用户名

        Returns:
            (是否有效, 错误信息)
        """
        if not username:
            return False, "用户名不能为空"

        min_len = config.security.min_username_length
        max_len = config.security.max_username_length

        if len(username) < min_len:
            return False, f"用户名至少需要{min_len}个字符"

        if len(username) > max_len:
            return False, f"用户名不能超过{max_len}个字符"

        if not cls.USERNAME_PATTERN.match(username):
            return False, "用户名只能包含字母、数字和下划线，且必须以字母开头"

        return True, ""

    @classmethod
    def validate_password(cls, password: str) -> Tuple[bool, str]:
        """
        验证密码

        Args:
            password: 密码

        Returns:
            (是否有效, 错误信息)
        """
        if not password:
            return False, "密码不能为空"

        min_len = config.security.min_password_length
        max_len = config.security.max_password_length

        if len(password) < min_len:
            return False, f"密码至少需要{min_len}个字符"

        if len(password) > max_len:
            return False, f"密码不能超过{max_len}个字符"

        return True, ""

    @classmethod
    def validate_email(cls, email: Optional[str]) -> Tuple[bool, str]:
        """
        验证邮箱

        Args:
            email: 邮箱地址

        Returns:
            (是否有效, 错误信息)
        """
        if not email:
            return True, ""  # 邮箱可选

        if len(email) > 100:
            return False, "邮箱地址过长"

        if not cls.EMAIL_PATTERN.match(email):
            return False, "邮箱格式不正确"

        return True, ""


class Logger:
    """简单的日志记录器"""

    LEVELS = {"DEBUG": 0, "INFO": 1, "WARNING": 2, "ERROR": 3}
    COLORS = {
        "DEBUG": "\033[36m",  # 青色
        "INFO": "\033[32m",  # 绿色
        "WARNING": "\033[33m",  # 黄色
        "ERROR": "\033[31m",  # 红色
        "RESET": "\033[0m",  # 重置
    }

    def __init__(self, name: str = "app", level: str = "INFO"):
        self.name = name
        self.level = level

    def _log(self, level: str, message: str):
        """内部日志方法"""
        if self.LEVELS.get(level, 0) >= self.LEVELS.get(self.level, 0):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            color = self.COLORS.get(level, "")
            reset = self.COLORS["RESET"]
            print(f"{color}[{timestamp}] [{level}] {self.name}: {message}{reset}")

    def debug(self, message: str):
        self._log("DEBUG", message)

    def info(self, message: str):
        self._log("INFO", message)

    def warning(self, message: str):
        self._log("WARNING", message)

    def error(self, message: str):
        self._log("ERROR", message)


# 创建默认实例
password_hasher = PasswordHasher()
validator = Validator()
logger = Logger(level="DEBUG" if config.debug else "INFO")


def require_login(func):
    """
    装饰器：要求用户登录

    Usage:
        @require_login
        def some_method(self):
            pass
    """

    @wraps(func)
    def wrapper(self, *args, **kwargs):
        if not self.current_user:
            logger.warning("操作需要登录")
            print("❌ 请先登录！")
            return None
        return func(self, *args, **kwargs)

    return wrapper


def require_admin(func):
    """
    装饰器：要求管理员权限

    Usage:
        @require_admin
        def admin_only_method(self):
            pass
    """

    @wraps(func)
    def wrapper(self, *args, **kwargs):
        if not self.current_user:
            logger.warning("操作需要登录")
            print("❌ 请先登录！")
            return None
        if not self.current_user.get("is_admin"):
            logger.warning(f"用户 {self.current_user.get('username')} 尝试访问管理员功能")
            print("❌ 权限不足！仅管理员可执行此操作")
            return None
        return func(self, *args, **kwargs)

    return wrapper