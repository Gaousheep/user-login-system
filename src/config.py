"""
配置管理模块
支持从环境变量和配置文件加载配置
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path


@dataclass
class DatabaseConfig:
    """数据库配置"""
    host: str = "127.0.0.1"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = "user_system"
    charset: str = "utf8mb4"

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """从环境变量加载配置"""
        return cls(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "user_system"),
            charset=os.getenv("DB_CHARSET", "utf8mb4"),
        )

    def to_dict(self, include_db: bool = True) -> dict:
        """转换为pymysql连接参数"""
        config = {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "passwd": self.password,
            "charset": self.charset,
        }
        if include_db:
            config["db"] = self.database
        return config


@dataclass
class SecurityConfig:
    """安全配置"""
    password_salt: str = "default_salt_change_in_production"
    min_password_length: int = 6
    max_password_length: int = 128
    min_username_length: int = 3
    max_username_length: int = 20
    hash_algorithm: str = "sha256"

    @classmethod
    def from_env(cls) -> "SecurityConfig":
        """从环境变量加载配置"""
        return cls(
            password_salt=os.getenv("PASSWORD_SALT", cls.password_salt),
            min_password_length=int(os.getenv("MIN_PASSWORD_LENGTH", "6")),
            max_password_length=int(os.getenv("MAX_PASSWORD_LENGTH", "128")),
        )


@dataclass
class AppConfig:
    """应用总配置"""
    app_name: str = "User Login System"
    version: str = "1.0.0"
    debug: bool = False
    admin_username: str = "admin"
    admin_default_password: str = "admin123"
    admin_email: str = "admin@system.com"

    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)

    @classmethod
    def from_env(cls) -> "AppConfig":
        """从环境变量加载完整配置"""
        return cls(
            app_name=os.getenv("APP_NAME", "User Login System"),
            version=os.getenv("APP_VERSION", "1.0.0"),
            debug=os.getenv("DEBUG", "false").lower() == "true",
            admin_username=os.getenv("ADMIN_USERNAME", "admin"),
            admin_default_password=os.getenv("ADMIN_PASSWORD", "admin123"),
            admin_email=os.getenv("ADMIN_EMAIL", "admin@system.com"),
            database=DatabaseConfig.from_env(),
            security=SecurityConfig.from_env(),
        )


# 全局配置实例
config = AppConfig.from_env()