"""
User Login System
一个功能完整的Python用户登录系统

Features:
    - 用户注册与登录
    - 密码SHA256加密
    - 管理员权限控制
    - MySQL数据库存储
    - 登录日志记录
    - 命令行交互界面

Usage:
    from src import auth

    # 注册
    auth.register("username", "password", "email@example.com")

    # 登录
    auth.login("username", "password")

    # 获取当前用户
    print(auth.current_user)
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .auth import auth, AuthManager
from .database import db, DatabaseManager
from .models import User, LoginLog
from .config import config, AppConfig
from .utils import password_hasher, validator, logger

__all__ = [
    "auth",
    "AuthManager",
    "db",
    "DatabaseManager",
    "User",
    "LoginLog",
    "config",
    "AppConfig",
    "password_hasher",
    "validator",
    "logger",
]