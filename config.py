# -*- coding: utf-8 -*-
"""
配置文件
"""

# ==================== 监控配置 ====================
# 监控间隔（分钟）
MONITOR_INTERVAL = 30

# 监控商品列表
PRODUCTS = [
    {
        "name": "iPhone 15 128GB",
        "url": "https://item.jd.com/100040149112.html",
        "target_price": 5999
    },
    {
        "name": "小米14 12+256GB",
        "url": "https://item.jd.com/100061751760.html",
        "target_price": 3999
    },
    {
        "name": "iPad Air 5",
        "url": "https://item.jd.com/100022960992.html",
        "target_price": 4399
    },
    {
        "name": "MacBook Air M2",
        "url": "https://item.jd.com/100038485238.html",
        "target_price": 8999
    },
    {
        "name": "索尼WH-1000XM5",
        "url": "https://item.jd.com/100021208446.html",
        "target_price": 2499
    },
    {
        "name": "戴森V15吸尘器",
        "url": "https://item.jd.com/100011656639.html",
        "target_price": 4990
    },
    {
        "name": "Switch OLED",
        "url": "https://item.jd.com/100025234736.html",
        "target_price": 2099
    },
    {
        "name": "AirPods Pro 2",
        "url": "https://item.jd.com/100038005639.html",
        "target_price": 1899
    },
    {
        "name": "Kindle Paperwhite5",
        "url": "https://item.jd.com/100024138298.html",
        "target_price": 1099
    },
    {
        "name": "罗技MX Master 3S",
        "url": "https://item.jd.com/100039683234.html",
        "target_price": 699
    }
]

# ==================== 邮件配置 ====================
# 发件邮箱（QQ邮箱示例）
EMAIL_SENDER = "your_email@qq.com"
# 邮箱授权码（不是登录密码，去邮箱设置里获取）
EMAIL_PASSWORD = "your_auth_code"
# 收件邮箱
EMAIL_RECEIVER = "receiver@example.com"
# SMTP服务器
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 465

# ==================== 微信提醒配置 ====================
# 方案1：Server酱（最简单，推荐）
# 去 https://sct.ftqq.com/ 获取SendKey
SERVERCHAN_KEY = ""

# 方案2：企业微信（更稳定，需要注册企业微信）
WECHAT_CORP_ID = ""
WECHAT_AGENT_ID = ""
WECHAT_SECRET = ""

# ==================== 数据库配置 ====================
DATABASE = "price_monitor.db"
