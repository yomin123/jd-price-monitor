# -*- coding: utf-8 -*-
"""
数据库模型
"""
import sqlite3
from datetime import datetime
from config import DATABASE


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # 商品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            target_price REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 价格历史表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            price REAL,
            original_price REAL,
            stock_status TEXT,
            crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("数据库初始化完成")


class Product:
    @staticmethod
    def add(name, url, target_price=None):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, url, target_price) VALUES (?, ?, ?)",
            (name, url, target_price)
        )
        conn.commit()
        product_id = cursor.lastrowid
        conn.close()
        return product_id
    
    @staticmethod
    def get_all():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY created_at DESC")
        products = cursor.fetchall()
        conn.close()
        return [dict(p) for p in products]
    
    @staticmethod
    def get_by_id(product_id):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()
        conn.close()
        return dict(product) if product else None


class PriceHistory:
    @staticmethod
    def add(product_id, price, original_price, stock_status):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO price_history (product_id, price, original_price, stock_status) VALUES (?, ?, ?, ?)",
            (product_id, price, original_price, stock_status)
        )
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_latest(product_id, limit=1):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM price_history WHERE product_id = ? ORDER BY crawled_at DESC LIMIT ?",
            (product_id, limit)
        )
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]
    
    @staticmethod
    def get_history(product_id, days=7):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM price_history 
               WHERE product_id = ? 
               AND crawled_at >= datetime('now', '-{} days')
               ORDER BY crawled_at ASC""".format(days),
            (product_id,)
        )
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]
