# -*- coding: utf-8 -*-
"""
Flask Web应用
"""
from flask import Flask, render_template, jsonify, request
from models import Product, PriceHistory, init_db
from crawler import JDCrawler
import json

app = Flask(__name__)
crawler = JDCrawler()


@app.route('/')
def index():
    """首页"""
    products = Product.get_all()
    
    # 获取每个商品的最新价格
    for product in products:
        latest = PriceHistory.get_latest(product['id'])
        if latest:
            product['current_price'] = latest[0].get('price')
            product['stock_status'] = latest[0].get('stock_status')
            product['last_update'] = latest[0].get('crawled_at')
    
    return render_template('index.html', products=products)


@app.route('/products')
def products():
    """商品列表页"""
    products = Product.get_all()
    return render_template('products.html', products=products)


@app.route('/api/products')
def api_products():
    """API：获取所有商品"""
    products = Product.get_all()
    
    for product in products:
        latest = PriceHistory.get_latest(product['id'])
        if latest:
            product['current_price'] = latest[0].get('price')
            product['stock_status'] = latest[0].get('stock_status')
    
    return jsonify(products)


@app.route('/history/<int:product_id>')
def history(product_id):
    """价格历史页"""
    product = Product.get_by_id(product_id)
    if not product:
        return "商品不存在", 404
    
    history_data = PriceHistory.get_history(product_id, days=30)
    return render_template('history.html', product=product, history=history_data)


@app.route('/api/history/<int:product_id>')
def api_history(product_id):
    """API：获取价格历史数据"""
    days = request.args.get('days', 7, type=int)
    history_data = PriceHistory.get_history(product_id, days=days)
    return jsonify(history_data)


@app.route('/api/refresh/<int:product_id>', methods=['POST'])
def refresh_product(product_id):
    """手动刷新单个商品价格"""
    product = Product.get_by_id(product_id)
    if not product:
        return jsonify({'error': '商品不存在'}), 404
    
    info = crawler.get_product_info(product['url'])
    if info:
        PriceHistory.add(
            product_id,
            info['price'],
            info['original_price'],
            info['stock_status']
        )
        return jsonify({
            'success': True,
            'price': info['price'],
            'stock_status': info['stock_status']
        })
    else:
        return jsonify({'error': '获取失败'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
