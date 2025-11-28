"""
用户登录系统 - 主程序入口

一个功能完整的命令行用户管理系统，支持：
- 用户注册与登录
- 密码加密存储
- 管理员权限管理
- 登录日志记录

Author: Your Name
License: MIT
"""

from .cli import CLI
from .utils import logger


def main():
    """程序主入口"""
    try:
        cli = CLI()
        cli.run()
    except Exception as e:
        logger.error(f"程序异常退出: {e}")
        raise


if __name__ == "__main__":
    main()