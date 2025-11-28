"""
命令行界面模块
提供交互式菜单系统
"""

from typing import Optional, Callable
from functools import wraps

from .auth import auth
from .utils import logger


def clear_screen():
    """清屏（跨平台）"""
    import os
    os.system('cls' if os.name == 'nt' else 'clear')


def pause():
    """暂停等待用户输入"""
    input("\n按回车键继续...")


def print_header(title: str, width: int = 50):
    """打印标题头"""
    print("\n" + "=" * width)
    print(f"{title:^{width}}")
    print("=" * width)


def print_table(headers: list, rows: list, col_widths: list = None):
    """
    打印表格

    Args:
        headers: 表头列表
        rows: 数据行列表
        col_widths: 列宽列表
    """
    if not col_widths:
        col_widths = [15] * len(headers)

    # 打印表头
    header_line = "│".join([f" {h:<{w}} " for h, w in zip(headers, col_widths)])
    separator = "┼".join(["─" * (w + 2) for w in col_widths])

    print("┌" + separator.replace("┼", "┬") + "┐")
    print("│" + header_line + "│")
    print("├" + separator + "┤")

    # 打印数据行
    for row in rows:
        row_line = "│".join([f" {str(v):<{w}} " for v, w in zip(row, col_widths)])
        print("│" + row_line + "│")

    print("└" + separator.replace("┼", "┴") + "┘")


class CLI:
    """
    命令行界面类

    提供交互式菜单和用户操作界面
    """

    def __init__(self):
        self.running = True

    def run(self):
        """运行主程序"""
        print_header("🔐 用户登录系统", 50)
        print("\n欢迎使用用户登录系统！")

        while self.running:
            try:
                if auth.current_user:
                    self._show_user_menu()
                else:
                    self._show_main_menu()
            except KeyboardInterrupt:
                print("\n\n👋 程序被中断，再见！")
                break
            except Exception as e:
                logger.error(f"发生错误: {e}")
                print(f"\n❌ 发生错误: {e}")
                pause()

    def _show_main_menu(self):
        """显示主菜单（未登录）"""
        print_header("📋 主菜单", 40)
        print("\n  1. 📝 注册新账户")
        print("  2. 🔑 登录")
        print("  3. 🚪 退出系统")

        choice = input("\n请选择操作 [1-3]: ").strip()

        actions = {
            "1": self._register,
            "2": self._login,
            "3": self._exit,
        }

        action = actions.get(choice)
        if action:
            action()
        else:
            print("\n⚠️  无效的选择，请重新输入")

    def _show_user_menu(self):
        """显示用户菜单（已登录）"""
        user = auth.current_user
        is_admin = user.is_admin

        title = "👑 管理员菜单" if is_admin else "👤 用户菜单"
        print_header(title, 40)
        print(f"\n当前用户: {user.username} ({user.role})")

        if is_admin:
            print("\n  1. 📊 用户统计")
            print("  2. 📋 查看所有用户")
            print("  3. 🔍 搜索用户")
            print("  4. 👤 查看用户详情")
            print("  5. ✏️  修改用户信息")
            print("  6. 🗑️  删除用户")
            print("  7. 📜 查看登录日志")
            print("  8. 🔒 修改我的密码")
            print("  9. 🚪 退出登录")
        else:
            print("\n  1. 👤 查看我的信息")
            print("  2. 🔒 修改密码")
            print("  3. 🚪 退出登录")

        max_choice = "9" if is_admin else "3"
        choice = input(f"\n请选择操作 [1-{max_choice}]: ").strip()

        if is_admin:
            admin_actions = {
                "1": self._show_stats,
                "2": self._list_users,
                "3": self._search_users,
                "4": self._view_user,
                "5": self._modify_user,
                "6": self._delete_user,
                "7": self._view_logs,
                "8": self._change_password,
                "9": self._logout,
            }
            action = admin_actions.get(choice)
        else:
            user_actions = {
                "1": self._view_my_info,
                "2": self._change_password,
                "3": self._logout,
            }
            action = user_actions.get(choice)

        if action:
            action()
        else:
            print("\n⚠️  无效的选择，请重新输入")

    # ==================== 主菜单操作 ====================

    def _register(self):
        """注册新用户"""
        print_header("📝 用户注册", 40)

        username = input("\n请输入用户名: ").strip()
        password = input("请输入密码: ").strip()
        confirm = input("请确认密码: ").strip()

        if password != confirm:
            print("\n❌ 两次输入的密码不一致")
            pause()
            return

        email = input("请输入邮箱 (可选，直接回车跳过): ").strip()

        success, message = auth.register(username, password, email or None)

        if success:
            print(f"\n✅ {message}")
        else:
            print(f"\n❌ {message}")

        pause()

    def _login(self):
        """用户登录"""
        print_header("🔑 用户登录", 40)

        username = input("\n请输入用户名: ").strip()
        password = input("请输入密码: ").strip()

        success, message = auth.login(username, password)

        if success:
            print(f"\n✅ {message}")
        else:
            print(f"\n❌ {message}")

        pause()

    def _exit(self):
        """退出系统"""
        confirm = input("\n确定要退出吗？(y/n): ").strip().lower()
        if confirm == 'y':
            print("\n👋 感谢使用，再见！")
            self.running = False

    def _logout(self):
        """退出登录"""
        message = auth.logout()
        print(f"\n✅ {message}")
        pause()

    # ==================== 用户操作 ====================

    def _view_my_info(self):
        """查看个人信息"""
        print_header("👤 我的信息", 40)

        info = auth.get_user_info()
        if info:
            self._print_user_info(info)

        pause()

    def _change_password(self):
        """修改密码"""
        print_header("🔒 修改密码", 40)

        old_pwd = input("\n请输入当前密码: ").strip()
        new_pwd = input("请输入新密码: ").strip()
        confirm = input("请确认新密码: ").strip()

        if new_pwd != confirm:
            print("\n❌ 两次输入的密码不一致")
            pause()
            return

        success, message = auth.change_password(old_pwd, new_pwd)

        if success:
            print(f"\n✅ {message}")
        else:
            print(f"\n❌ {message}")

        pause()

    # ==================== 管理员操作 ====================

    def _show_stats(self):
        """显示用户统计"""
        print_header("📊 用户统计", 40)

        stats = auth.get_user_stats()
        if stats:
            print(f"\n  总用户数:   {stats['total_users']}")
            print(f"  管理员:     {stats['admin_users']}")
            print(f"  普通用户:   {stats['normal_users']}")
            print(f"  活跃用户:   {stats['active_users']}")
            print(f"  禁用用户:   {stats['inactive_users']}")

        pause()

    def _list_users(self):
        """列出所有用户"""
        print_header("📋 用户列表", 60)

        users = auth.get_all_users()
        if users:
            headers = ["ID", "用户名", "邮箱", "角色", "状态"]
            rows = []
            for u in users:
                role = "管理员" if u.get("is_admin") else "用户"
                status = "正常" if u.get("is_active", True) else "禁用"
                rows.append([
                    u.get("id", ""),
                    u.get("username", ""),
                    u.get("email", "-") or "-",
                    role,
                    status,
                ])
            print()
            print_table(headers, rows, [6, 15, 25, 8, 8])
            print(f"\n共 {len(users)} 个用户")
        else:
            print("\n暂无用户数据")

        pause()

    def _search_users(self):
        """搜索用户"""
        print_header("🔍 搜索用户", 40)

        keyword = input("\n请输入搜索关键词: ").strip()
        if not keyword:
            print("\n⚠️  请输入搜索关键词")
            pause()
            return

        users = auth.search_users(keyword)
        if users:
            print(f"\n找到 {len(users)} 个匹配的用户:\n")
            for u in users:
                print(f"  - {u.get('username')} ({u.get('email', '无邮箱')})")
        else:
            print("\n未找到匹配的用户")

        pause()

    def _view_user(self):
        """查看用户详情"""
        print_header("👤 用户详情", 40)

        username = input("\n请输入用户名: ").strip()
        if not username:
            return

        info = auth.get_user_info(username)
        if info:
            self._print_user_info(info)

        pause()

    def _modify_user(self):
        """修改用户信息"""
        print_header("✏️ 修改用户", 40)

        username = input("\n请输入要修改的用户名: ").strip()
        if not username:
            return

        print("\n请输入新信息（留空则不修改）:")
        new_username = input("新用户名: ").strip()
        new_password = input("新密码: ").strip()
        new_email = input("新邮箱: ").strip()

        is_active_input = input("是否激活 (y/n，留空不修改): ").strip().lower()

        new_data = {}
        if new_username:
            new_data["username"] = new_username
        if new_password:
            new_data["password"] = new_password
        if new_email:
            new_data["email"] = new_email
        if is_active_input in ('y', 'n'):
            new_data["is_active"] = is_active_input == 'y'

        if not new_data:
            print("\n⚠️  未输入任何修改内容")
            pause()
            return

        success, message = auth.modify_user(username, new_data)

        if success:
            print(f"\n✅ {message}")
        else:
            print(f"\n❌ {message}")

        pause()

    def _delete_user(self):
        """删除用户"""
        print_header("🗑️ 删除用户", 40)

        username = input("\n请输入要删除的用户名: ").strip()
        if not username:
            return

        confirm = input(f"\n⚠️  确定要删除用户 '{username}' 吗？(yes/no): ").strip()

        if confirm.lower() != 'yes':
            print("\n操作已取消")
            pause()
            return

        success, message = auth.delete_user(username)

        if success:
            print(f"\n✅ {message}")
        else:
            print(f"\n❌ {message}")

        pause()

    def _view_logs(self):
        """查看登录日志"""
        print_header("📜 登录日志", 70)

        limit = input("\n显示最近多少条记录 (默认20): ").strip()
        limit = int(limit) if limit.isdigit() else 20

        logs = auth.get_login_logs(limit)

        if logs:
            headers = ["时间", "用户名", "状态", "失败原因"]
            rows = []
            for log in logs:
                rows.append([
                    log.get("login_time", ""),
                    log.get("username", ""),
                    "✅ 成功" if log.get("status") == "success" else "❌ 失败",
                    log.get("fail_reason", "-") or "-",
                ])
            print()
            print_table(headers, rows, [20, 15, 10, 20])
            print(f"\n共显示 {len(logs)} 条记录")
        else:
            print("\n暂无登录日志")

        pause()

    # ==================== 辅助方法 ====================

    def _print_user_info(self, info: dict):
        """打印用户信息"""
        labels = {
            "id": "ID",
            "username": "用户名",
            "email": "邮箱",
            "is_admin": "角色",
            "is_active": "状态",
            "created_at": "注册时间",
            "updated_at": "更新时间",
            "last_login": "最后登录",
        }

        print()
        for key, label in labels.items():
            value = info.get(key)
            if key == "is_admin":
                value = "管理员" if value else "普通用户"
            elif key == "is_active":
                value = "正常" if value else "已禁用"
            elif not value:
                value = "-"
            print(f"  {label}: {value}")