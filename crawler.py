# -*- coding: utf-8 -*-
"""
京东商品爬虫
"""
import re
import requests
from bs4 import BeautifulSoup
import time
import random


class JDCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://www.jd.com/'
        }
    
    def get_product_info(self, url):
        """获取商品信息"""
        try:
            time.sleep(random.uniform(1, 3))  # 随机延迟
            
            response = self.session.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                print(f"请求失败: {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取商品ID
            product_id = self._extract_product_id(url)
            
            # 获取商品名称
            name = self._get_name(soup)
            
            # 获取价格
            price_info = self._get_price(product_id)
            
            # 获取库存状态
            stock_status = self._get_stock_status(soup)
            
            return {
                'product_id': product_id,
                'name': name,
                'price': price_info.get('price'),
                'original_price': price_info.get('original_price'),
                'stock_status': stock_status,
                'url': url
            }
            
        except Exception as e:
            print(f"爬取失败: {e}")
            return None
    
    def _extract_product_id(self, url):
        """从URL提取商品ID"""
        match = re.search(r'/(\d+)\.html', url)
        return match.group(1) if match else None
    
    def _get_name(self, soup):
        """获取商品名称"""
        # 尝试多种选择器
        selectors = [
            '.sku-name',
            '.product-intro .name',
            'h1',
            '[class*="title"]',
            '.itemInfo-wrap h1'
        ]
        
        for selector in selectors:
            elem = soup.select_one(selector)
            if elem:
                return elem.get_text(strip=True)
        
        return "未知商品"
    
    def _get_price(self, product_id):
        """获取价格（通过京东价格API）"""
        try:
            if not product_id:
                return {'price': None, 'original_price': None}
            
            price_url = f"https://p.3.cn/prices/mgets?skuIds=J_{product_id}"
            response = self.session.get(price_url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    price_data = data[0]
                    return {
                        'price': float(price_data.get('p', 0)) if price_data.get('p') else None,
                        'original_price': float(price_data.get('m', 0)) if price_data.get('m') else None
                    }
            
            return {'price': None, 'original_price': None}
            
        except Exception as e:
            print(f"获取价格失败: {e}")
            return {'price': None, 'original_price': None}
    
    def _get_stock_status(self, soup):
        """获取库存状态"""
        # 尝试多种方式判断库存
        stock_text = "未知"
        
        # 方法1：查找库存相关文字
        stock_elem = soup.find(text=re.compile(r'(有货|无货|现货|缺货|预订)'))
        if stock_elem:
            stock_text = stock_elem.strip()
        
        # 方法2：查找加入购物车按钮
        add_btn = soup.select_one('#InitCartUrl, .btn-addtocart, [clstag*="addtocart"]')
        if add_btn:
            btn_text = add_btn.get_text(strip=True)
            if '加入购物车' in btn_text:
                stock_text = "有货"
            elif '无货' in btn_text or '缺货' in btn_text:
                stock_text = "无货"
        
        return stock_text


if __name__ == "__main__":
    # 测试
    crawler = JDCrawler()
    test_url = "https://item.jd.com/100040149112.html"
    info = crawler.get_product_info(test_url)
    print(info)
