# -*- coding: utf-8 -*-
"""
通知模块 - 邮件和微信提醒
"""
import smtplib
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import (
    EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER,
    SMTP_SERVER, SMTP_PORT,
    SERVERCHAN_KEY, WECHAT_CORP_ID, WECHAT_AGENT_ID, WECHAT_SECRET
)


class Notifier:
    def __init__(self):
        self.wechat_token = None
    
    def send_email(self, subject, content):
        """发送邮件"""
        try:
            if not all([EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER]):
                print("邮件配置不完整，跳过邮件发送")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = EMAIL_SENDER
            msg['To'] = EMAIL_RECEIVER
            msg['Subject'] = subject
            
            msg.attach(MIMEText(content, 'html', 'utf-8'))
            
            server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
            server.quit()
            
            print(f"邮件发送成功: {subject}")
            return True
            
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False
    
    def send_wechat_serverchan(self, title, content):
        """通过Server酱发送微信消息"""
        try:
            if not SERVERCHAN_KEY:
                print("Server酱Key未配置，跳过微信发送")
                return False
            
            url = f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send"
            data = {
                'title': title,
                'desp': content
            }
            
            response = requests.post(url, data=data, timeout=10)
            result = response.json()
            
            if result.get('code') == 0:
                print(f"微信消息发送成功: {title}")
                return True
            else:
                print(f"微信消息发送失败: {result}")
                return False
                
        except Exception as e:
            print(f"微信消息发送失败: {e}")
            return False
    
    def _get_wechat_token(self):
        """获取企业微信access_token"""
        if self.wechat_token:
            return self.wechat_token
        
        try:
            url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={WECHAT_CORP_ID}&corpsecret={WECHAT_SECRET}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data.get('access_token'):
                self.wechat_token = data['access_token']
                return self.wechat_token
            else:
                print(f"获取微信token失败: {data}")
                return None
                
        except Exception as e:
            print(f"获取微信token失败: {e}")
            return None
    
    def send_wechat_work(self, content):
        """通过企业微信发送消息"""
        try:
            if not all([WECHAT_CORP_ID, WECHAT_AGENT_ID, WECHAT_SECRET]):
                print("企业微信配置不完整，跳过")
                return False
            
            token = self._get_wechat_token()
            if not token:
                return False
            
            url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"
            data = {
                'touser': '@all',
                'msgtype': 'text',
                'agentid': WECHAT_AGENT_ID,
                'text': {'content': content}
            }
            
            response = requests.post(url, json=data, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                print(f"企业微信消息发送成功")
                return True
            else:
                print(f"企业微信消息发送失败: {result}")
                return False
                
        except Exception as e:
            print(f"企业微信消息发送失败: {e}")
            return False
    
    def notify_price_drop(self, product_name, current_price, target_price, url):
        """价格降价通知"""
        subject = f"【降价提醒】{product_name}"
        
        email_content = f"""
        <h2>🎉 商品价格降价提醒</h2>
        <p><strong>商品：</strong>{product_name}</p>
        <p><strong>当前价格：</strong><span style="color:red;font-size:20px;">¥{current_price}</span></p>
        <p><strong>目标价格：</strong>¥{target_price}</p>
        <p><strong>链接：</strong><a href="{url}">点击购买</a></p>
        <hr>
        <p style="color:#999;">此邮件由京东价格监控系统自动发送</p>
        """
        
        wechat_content = f"""🎉 降价提醒

商品：{product_name}
当前价格：¥{current_price}
目标价格：¥{target_price}

链接：{url}"""
        
        # 发送通知
        self.send_email(subject, email_content)
        self.send_wechat_serverchan(subject, wechat_content)
        self.send_wechat_work(wechat_content)
    
    def notify_stock_change(self, product_name, stock_status, url):
        """库存变化通知"""
        subject = f"【库存提醒】{product_name}"
        
        email_content = f"""
        <h2>📦 商品库存变化提醒</h2>
        <p><strong>商品：</strong>{product_name}</p>
        <p><strong>库存状态：</strong>{stock_status}</p>
        <p><strong>链接：</strong><a href="{url}">点击查看</a></p>
        <hr>
        <p style="color:#999;">此邮件由京东价格监控系统自动发送</p>
        """
        
        wechat_content = f"""📦 库存提醒

商品：{product_name}
库存状态：{stock_status}

链接：{url}"""
        
        self.send_email(subject, email_content)
        self.send_wechat_serverchan(subject, wechat_content)
        self.send_wechat_work(wechat_content)
