# -*- coding: utf-8 -*-
"""把二维码合成成"微信支付 / 支付宝"样式的收款码卡片（内容其实是整蛊文字）。"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'public', 'images', 'donate')
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = r'C:\Windows\Fonts\msyhbd.ttc'
FONT = r'C:\Windows\Fonts\msyh.ttc'


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(r'C:\Windows\Fonts\simhei.ttf', size)


def build(qr_path, brand, color, subtitle, out_name):
    W, H = 600, 780
    card = Image.new('RGB', (W, H), '#ffffff')
    d = ImageDraw.Draw(card)

    # 顶部品牌条
    d.rounded_rectangle([0, 0, W, 108], radius=24, fill=color)
    d.rectangle([0, 60, W, 108], fill=color)
    f_brand = font(FONT_BOLD, 38)
    f_small = font(FONT, 18)
    tw = d.textlength(brand, font=f_brand)
    d.text(((W - tw) / 2, 26), brand, font=f_brand, fill='#ffffff')
    sub = '扫码支持 · 全站免费'
    sw = d.textlength(sub, font=f_small)
    d.text(((W - sw) / 2, 76), sub, font=f_small, fill='#ffffff')

    # 二维码
    qr = Image.open(qr_path).convert('RGB').resize((470, 470), Image.LANCZOS)
    card.paste(qr, (65, 140))

    # 文案
    f1 = font(FONT_BOLD, 22)
    f2 = font(FONT, 17)
    f3 = font(FONT, 14)
    t1 = '扫一扫，请作者喝杯咖啡'
    t2 = '（真的只是请喝咖啡）'
    t3 = '本站全部内容免费 · 打赏纯属心意'
    for text, f, y, c in [
        (t1, f1, 632, '#1f2937'),
        (t2, f2, 668, '#64748b'),
        (t3, f3, 730, '#94a3b8'),
    ]:
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=c)

    # 左右点缀
    d.ellipse([28, 300, 40, 312], fill=color)
    d.ellipse([560, 440, 572, 452], fill=color)

    path = os.path.join(OUT, out_name)
    card.save(path, optimize=True)
    print('written', path, card.size)


build(os.path.join(ROOT, 'tools', 'qr-wechat.png'), '微信支付', '#07C160',
      '扫一扫，请作者喝杯咖啡', 'wechat.png')
build(os.path.join(ROOT, 'tools', 'qr-alipay.png'), '支付宝', '#1677FF',
      '扫一扫，请作者喝杯奶茶', 'alipay.png')
