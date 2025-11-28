# 🔐 User Login System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MySQL](https://img.shields.io/badge/MySQL-5.7+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**一个完整、安全、易用的用户认证系统，基于 Python 和 MySQL 构建。**

</div>

---

## ✨ 特性

- 🔒 **安全密码存储** - SHA256 加密 + 盐值保护
- 👥 **用户管理** - 注册、登录、登出、删除
- 👑 **管理员系统** - 基于角色的权限控制
- 📊 **用户统计** - 管理员数据面板
- 📜 **登录日志** - 记录所有登录尝试
- 🎨 **美观界面** - 交互式命令行界面
- ⚙️ **可配置** - 支持环境变量配置

## 📸 效果展示
═══════════════════════════════════════════
🔐 用户登录系统
═══════════════════════════════════════════

📝 注册新账户
🔑 登录
🚪 退出系统
请选择操作 [1-3]:

text


## 🚀 快速开始

### 环境要求

- Python 3.8+
- MySQL 5.7+

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/Gaousheep/user-login-system.git
cd user-login-system

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置数据库
cp .env.example .env
# 编辑 .env 文件，填入你的数据库信息

# 4. 运行程序
python -m src.main
默认管理员账户
用户名	密码
admin	admin123
⚠️ 首次登录后请立即修改默认密码！

📁 项目结构
text

user-login-system/
├── src/
│   ├── __init__.py      # 包初始化
│   ├── main.py          # 程序入口
│   ├── config.py        # 配置管理
│   ├── database.py      # 数据库操作
│   ├── models.py        # 数据模型
│   ├── auth.py          # 认证逻辑
│   ├── utils.py         # 工具函数
│   └── cli.py           # 命令行界面
├── requirements.txt     # 依赖列表
├── .env.example        # 环境变量示例
└── README.md           # 项目说明
⚙️ 配置说明
创建 文件：.env

env

# 数据库配置
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的数据库密码
DB_NAME=user_system

# 安全配置
PASSWORD_SALT=修改为随机字符串

# 管理员配置
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
📖 功能说明
普通用户
功能	说明
注册	创建新账户
登录	使用用户名和密码登录
查看信息	查看自己的账户信息
修改密码	修改登录密码
管理员
功能	说明
用户统计	查看系统用户数量
用户列表	查看所有注册用户
搜索用户	按用户名或邮箱搜索
修改用户	修改任意用户信息
删除用户	删除指定用户
登录日志	查看所有登录记录
🔒 安全特性
✅ 密码 SHA256 + 盐值加密
✅ SQL 注入防护（参数化查询）
✅ 输入格式验证
✅ 权限分级控制
✅ 登录日志审计
🛠️ 技术栈
语言：Python 3.8+
数据库：MySQL 5.7+
驱动：PyMySQL
📝 开源协议
MIT License - 查看 LICENSE 文件

⭐ 支持项目
如果这个项目对你有帮助，请给它一个 ⭐ Star！

<div align="center"></div> ```
Made with ❤️ by Gaousheep