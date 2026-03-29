# 京东价格监控系统

一个用于监控京东商品价格和库存变动的工具，支持邮件和微信提醒。

## 功能特性

- 监控京东商品价格变动
- 库存状态监控
- 价格历史曲线展示
- 邮件提醒
- 企业微信/Server酱微信提醒
- Web管理面板

## 技术栈

- Python 3.8+
- Flask
- SQLite
- requests
- BeautifulSoup4
- Chart.js

## 项目结构

```
jd-price-monitor/
├── app.py              # Flask主应用
├── crawler.py          # 京东爬虫
├── monitor.py          # 监控任务
├── config.py           # 配置文件
├── models.py           # 数据库模型
├── requirements.txt    # 依赖
├── README.md           # 说明文档
├── static/             # 静态文件
│   └── css/
│       └── style.css
└── templates/          # HTML模板
    ├── base.html
    ├── index.html
    ├── products.html
    └── history.html
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.py`，填写你的邮箱和微信配置：

```python
# 邮件配置
EMAIL_SENDER = "your_email@qq.com"      # 发件邮箱
EMAIL_PASSWORD = "your_auth_code"        # 邮箱授权码（不是密码）
EMAIL_RECEIVER = "receiver@example.com"  # 收件邮箱

# 微信配置（选填）
# 方案1：Server酱
SERVERCHAN_KEY = "your_serverchan_key"

# 方案2：企业微信
WECHAT_CORP_ID = "your_corp_id"
WECHAT_AGENT_ID = "your_agent_id"
WECHAT_SECRET = "your_secret"
```

### 3. 初始化数据库

```bash
python -c "from models import init_db; init_db()"
```

### 4. 添加监控商品

编辑 `config.py` 中的 `PRODUCTS` 列表：

```python
PRODUCTS = [
    {
        "name": "iPhone 15",
        "url": "https://item.jd.com/100040149112.html",
        "target_price": 5999  # 目标价格，低于此价会提醒
    },
    # 添加更多商品...
]
```

### 5. 启动Web面板

```bash
python app.py
```

访问 http://localhost:5000

### 6. 启动监控（后台运行）

```bash
python monitor.py
```

## 获取邮箱授权码

1. 登录QQ邮箱/163邮箱
2. 设置 -> 账户 -> 开启POP3/SMTP服务
3. 获取授权码（不是登录密码）

## 微信提醒配置

### Server酱（推荐，最简单）

1. 访问 https://sct.ftqq.com/
2. 用GitHub登录，获取SendKey
3. 填入 `config.py` 的 `SERVERCHAN_KEY`

### 企业微信（更稳定）

1. 注册企业微信
2. 创建应用，获取 CorpID、AgentID、Secret
3. 填入 `config.py`

## 部署到服务器（可选）

使用 nohup 或 screen 后台运行：

```bash
# 使用nohup
nohup python monitor.py > monitor.log 2>&1 &
nohup python app.py > app.log 2>&1 &

# 或使用screen
screen -S monitor
python monitor.py
# Ctrl+A+D  detach

screen -S web
python app.py
# Ctrl+A+D  detach
```

## 注意事项

- 爬虫有频率限制，建议监控间隔不少于30分钟
- 京东页面结构可能变化，需要定期更新爬虫
- 仅供学习使用，请遵守京东robots协议

## License

MIT
