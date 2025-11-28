"""
数据库操作模块
提供数据库连接和基础操作功能
"""

import pymysql
from pymysql import Error
from pymysql.cursors import DictCursor
from contextlib import contextmanager
from typing import Optional, List, Dict, Any, Generator, Tuple

from .config import config, DatabaseConfig
from .utils import logger


class DatabaseManager:
    """
    数据库管理器

    提供数据库连接管理和基础CRUD操作

    Usage:
        db = DatabaseManager()
        with db.get_connection() as (conn, cursor):
            cursor.execute("SELECT * FROM users")
            results = cursor.fetchall()
    """

    def __init__(self, db_config: DatabaseConfig = None):
        """
        初始化数据库管理器

        Args:
            db_config: 数据库配置，默认使用全局配置
        """
        self.config = db_config or config.database
        self._init_database()

    @contextmanager
    def get_connection(
            self,
            use_db: bool = True,
            use_dict_cursor: bool = False
    ) -> Generator[Tuple[pymysql.Connection, pymysql.cursors.Cursor], None, None]:
        """
        获取数据库连接的上下文管理器

        Args:
            use_db: 是否连接到指定数据库
            use_dict_cursor: 是否使用字典游标

        Yields:
            (connection, cursor) 元组

        Example:
            with db.get_connection() as (conn, cursor):
                cursor.execute("SELECT * FROM users")
        """
        connection = None
        cursor = None

        try:
            conn_params = self.config.to_dict(include_db=use_db)
            connection = pymysql.connect(**conn_params)

            cursor_class = DictCursor if use_dict_cursor else None
            cursor = connection.cursor(cursor_class)

            yield connection, cursor

        except Error as e:
            logger.error(f"数据库操作错误: {e}")
            if connection:
                connection.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def _init_database(self):
        """初始化数据库和表结构"""
        try:
            # 创建数据库
            with self.get_connection(use_db=False) as (conn, cursor):
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS {self.config.database} "
                    f"DEFAULT CHARSET {self.config.charset} "
                    f"COLLATE {self.config.charset}_unicode_ci"
                )
                conn.commit()

            # 创建表
            with self.get_connection() as (conn, cursor):
                self._create_tables(cursor)
                conn.commit()

            logger.info("数据库初始化完成")

        except Error as e:
            logger.error(f"数据库初始化失败: {e}")
            raise

    def _create_tables(self, cursor):
        """创建数据表"""
        # 用户表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(128) NOT NULL,
                email VARCHAR(100) UNIQUE,
                is_admin TINYINT(1) DEFAULT 0 COMMENT '是否管理员: 0-否, 1-是',
                is_active TINYINT(1) DEFAULT 1 COMMENT '是否激活: 0-否, 1-是',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                INDEX idx_username (username),
                INDEX idx_email (email),
                INDEX idx_is_admin (is_admin)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # 登录日志表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS login_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                username VARCHAR(50) NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address VARCHAR(45),
                status ENUM('success', 'failed') NOT NULL,
                fail_reason VARCHAR(100),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
                INDEX idx_user_id (user_id),
                INDEX idx_login_time (login_time)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

    def execute(
            self,
            sql: str,
            params: tuple = None,
            fetch: str = None
    ) -> Any:
        """
        执行SQL语句

        Args:
            sql: SQL语句
            params: 参数元组
            fetch: 获取方式 - 'one', 'all', None

        Returns:
            查询结果或受影响行数
        """
        with self.get_connection(use_dict_cursor=True) as (conn, cursor):
            cursor.execute(sql, params)

            if fetch == "one":
                return cursor.fetchone()
            elif fetch == "all":
                return cursor.fetchall()
            else:
                conn.commit()
                return cursor.rowcount

    def find_one(self, table: str, conditions: Dict[str, Any]) -> Optional[Dict]:
        """
        查询单条记录

        Args:
            table: 表名
            conditions: 查询条件字典

        Returns:
            记录字典或None
        """
        where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
        sql = f"SELECT * FROM {table} WHERE {where_clause}"
        return self.execute(sql, tuple(conditions.values()), fetch="one")

    def find_all(
            self,
            table: str,
            conditions: Dict[str, Any] = None,
            order_by: str = None,
            limit: int = None
    ) -> List[Dict]:
        """
        查询多条记录

        Args:
            table: 表名
            conditions: 查询条件字典
            order_by: 排序字段
            limit: 限制条数

        Returns:
            记录列表
        """
        sql = f"SELECT * FROM {table}"
        params = []

        if conditions:
            where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
            sql += f" WHERE {where_clause}"
            params = list(conditions.values())

        if order_by:
            sql += f" ORDER BY {order_by}"

        if limit:
            sql += f" LIMIT {limit}"

        return self.execute(sql, tuple(params) if params else None, fetch="all") or []

    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """
        插入记录

        Args:
            table: 表名
            data: 数据字典

        Returns:
            新记录ID
        """
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["%s"] * len(data))
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

        with self.get_connection() as (conn, cursor):
            cursor.execute(sql, tuple(data.values()))
            conn.commit()
            return cursor.lastrowid

    def update(
            self,
            table: str,
            data: Dict[str, Any],
            conditions: Dict[str, Any]
    ) -> int:
        """
        更新记录

        Args:
            table: 表名
            data: 更新数据字典
            conditions: 条件字典

        Returns:
            受影响行数
        """
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
        sql = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
        params = tuple(data.values()) + tuple(conditions.values())
        return self.execute(sql, params)

    def delete(self, table: str, conditions: Dict[str, Any]) -> int:
        """
        删除记录

        Args:
            table: 表名
            conditions: 条件字典

        Returns:
            受影响行数
        """
        where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
        sql = f"DELETE FROM {table} WHERE {where_clause}"
        return self.execute(sql, tuple(conditions.values()))

    def count(self, table: str, conditions: Dict[str, Any] = None) -> int:
        """
        统计记录数

        Args:
            table: 表名
            conditions: 条件字典

        Returns:
            记录数
        """
        sql = f"SELECT COUNT(*) as count FROM {table}"
        params = None

        if conditions:
            where_clause = " AND ".join([f"{k} = %s" for k in conditions.keys()])
            sql += f" WHERE {where_clause}"
            params = tuple(conditions.values())

        result = self.execute(sql, params, fetch="one")
        return result["count"] if result else 0


# 创建默认数据库实例
db = DatabaseManager()