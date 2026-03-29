# -*- coding: utf-8 -*-
"""
监控任务 - 定时抓取价格并发送提醒
"""
import time
from apscheduler.schedulers.background import BackgroundScheduler
from crawler import JDCrawler
from models import Product, PriceHistory
from notifier import Notifier
from config import PRODUCTS, MONITOR_INTERVAL


class PriceMonitor:
    def __init__(self):
        self.crawler = JDCrawler()
        self.notifier = Notifier()
        self.scheduler = BackgroundScheduler()
    
    def init_products(self):
        """初始化商品到数据库"""
        existing = Product.get_all()
        existing_urls = {p['url'] for p in existing}
        
        for item in PRODUCTS:
            if item['url'] not in existing_urls:
                Product.add(item['name'], item['url'], item.get('target_price'))
                print(f"添加商品: {item['name']}")
    
    def check_price(self, product):
        """检查单个商品价格"""
        print(f"正在检查: {product['name']}")
        
        info = self.crawler.get_product_info(product['url'])
        if not info:
            print(f"获取信息失败: {product['name']}")
            return
        
        # 保存价格历史
        PriceHistory.add(
            product['id'],
            info['price'],
            info['original_price'],
            info['stock_status']
        )
        
        print(f"  价格: ¥{info['price']}, 库存: {info['stock_status']}")
        
        # 检查是否降价到目标价格以下
        target_price = product.get('target_price')
        if target_price and info['price'] and info['price'] <= target_price:
            # 获取上次价格，确认是降价
            history = PriceHistory.get_latest(product['id'], limit=2)
            if len(history) >= 2:
                last_price = history[1]['price']
                if last_price and info['price'] < last_price:
                    print(f"🎉 降价提醒: {product['name']} 从 ¥{last_price} 降到 ¥{info['price']}")
                    self.notifier.notify_price_drop(
                        product['name'],
                        info['price'],
                        target_price,
                        product['url']
                    )
        
        # 检查库存变化（从无货变有货）
        history = PriceHistory.get_latest(product['id'], limit=2)
        if len(history) >= 2:
            last_stock = history[1]['stock_status']
            if '无货' in str(last_stock) and '有货' in str(info['stock_status']):
                print(f"📦 库存提醒: {product['name']} 有货了")
                self.notifier.notify_stock_change(
                    product['name'],
                    info['stock_status'],
                    product['url']
                )
    
    def check_all(self):
        """检查所有商品"""
        print(f"\n{'='*50}")
        print(f"开始监控任务: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print('='*50)
        
        products = Product.get_all()
        for product in products:
            try:
                self.check_price(product)
                time.sleep(2)  # 避免请求过快
            except Exception as e:
                print(f"检查失败 {product['name']}: {e}")
        
        print(f"监控任务完成\n")
    
    def start(self):
        """启动监控"""
        print("启动价格监控系统...")
        
        # 初始化商品
        self.init_products()
        
        # 立即执行一次
        self.check_all()
        
        # 添加定时任务
        self.scheduler.add_job(
            self.check_all,
            'interval',
            minutes=MONITOR_INTERVAL,
            id='price_check',
            replace_existing=True
        )
        
        self.scheduler.start()
        print(f"定时任务已启动，每 {MONITOR_INTERVAL} 分钟检查一次")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n停止监控")
            self.scheduler.shutdown()


if __name__ == "__main__":
    monitor = PriceMonitor()
    monitor.start()
