"""
数据模型模块
定义用户等实体的数据结构
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class User:
    """
    用户数据模型

    Attributes:
        id: 用户ID
        username: 用户名
        password: 密码哈希
        email: 邮箱
        is_admin: 是否管理员
        is_active: 是否激活
        created_at: 创建时间
        updated_at: 更新时间
        last_login: 最后登录时间
    """
    username: str
    password: str = ""
    email: Optional[str] = None
    id: Optional[int] = None
    is_admin: bool = False
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    def to_dict(self, exclude_password: bool = True) -> Dict[str, Any]:
        """
        转换为字典

        Args:
            exclude_password: 是否排除密码字段

        Returns:
            用户信息字典
        """
        data = asdict(self)

        if exclude_password:
            data.pop("password", None)

        # 格式化时间
        for key in ["created_at", "updated_at", "last_login"]:
            if data.get(key) and isinstance(data[key], datetime):
                data[key] = data[key].strftime("%Y-%m-%d %H:%M:%S")

        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """
        从字典创建用户对象

        Args:
            data: 用户数据字典

        Returns:
            User对象
        """
        return cls(
            id=data.get("id"),
            username=data.get("username", ""),
            password=data.get("password", ""),
            email=data.get("email"),
            is_admin=bool(data.get("is_admin", False)),
            is_active=bool(data.get("is_active", True)),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            last_login=data.get("last_login"),
        )

    @property
    def role(self) -> str:
        """获取用户角色名称"""
        return "管理员" if self.is_admin else "普通用户"

    @property
    def status(self) -> str:
        """获取用户状态"""
        return "正常" if self.is_active else "已禁用"

    def __str__(self) -> str:
        return f"User(id={self.id}, username={self.username}, role={self.role})"

    def __repr__(self) -> str:
        return self.__str__()


@dataclass
class LoginLog:
    """登录日志数据模型"""
    username: str
    status: str  # 'success' or 'failed'
    user_id: Optional[int] = None
    ip_address: Optional[str] = None
    fail_reason: Optional[str] = None
    id: Optional[int] = None
    login_time: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        if data.get("login_time") and isinstance(data["login_time"], datetime):
            data["login_time"] = data["login_time"].strftime("%Y-%m-%d %H:%M:%S")
        return data