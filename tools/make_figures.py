# -*- coding: utf-8 -*-
"""生成站点用的 SVG 配图（确定性数据，不依赖外部服务）。

用法：python tools/make_figures.py
输出：docs/public/figures/*.svg
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'public', 'figures')
os.makedirs(OUT, exist_ok=True)

FONT = "Inter, 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
INK = '#0f172a'
MUTED = '#64748b'
AXIS = '#94a3b8'
BLUE = '#2563eb'
CYAN = '#0891b2'
GREEN = '#059669'
ORANGE = '#ea580c'
RED = '#dc2626'
PURPLE = '#7c3aed'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text(x, y, s, size=14, color=INK, anchor='middle', weight='400'):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')


def start(w, h, title=''):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{FONT}" role="img">')
    head += ('<defs>'
             '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
             '<path d="M0,0 L10,5 L0,10 z" fill="#475569"/></marker>'
             '<marker id="ah-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
             f'<path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
             '</defs>')
    head += f'<rect x="0" y="0" width="{w}" height="{h}" rx="16" fill="#f8fafc"/>'
    head += f'<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="16" fill="none" stroke="#e2e8f0" stroke-width="1.5"/>'
    if title:
        head += text(w / 2, 32, title, 16, INK, 'middle', '700')
    return head


def save(name, parts):
    path = os.path.join(OUT, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts) + '\n</svg>\n')
    print('written', path)


def line(x1, y1, x2, y2, color='#475569', width=2, arrow=True, dash=None):
    a = f' marker-end="url(#ah)"' if arrow else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{a}{d}/>'


def box(x, y, w, h, title, sub=None, fill='#ffffff', stroke='#475569'):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>']
    if sub:
        out.append(text(x + w / 2, y + h / 2 - 3, title, 15, '#0f172a', 'middle', '600'))
        out.append(text(x + w / 2, y + h / 2 + 15, sub, 12, '#475569'))
    else:
        out.append(text(x + w / 2, y + h / 2 + 5, title, 15, '#0f172a', 'middle', '600'))
    return out


# ---------- 图 1：双闭环框图 ----------
def double_loop():
    p = [start(940, 330)]
    # 输入与求和点
    p.append(text(28, 146, 'n*', 16, INK, 'start', '700'))
    p.append(line(48, 140, 82, 140))
    p.append(f'<circle cx="96" cy="140" r="11" fill="#ffffff" stroke="#475569" stroke-width="1.8"/>')
    p.append(text(84, 124, '+', 15, MUTED))
    p.append(line(107, 140, 128, 140))
    # 前向通道
    p += box(128, 104, 120, 72, 'ASR', '转速调节器 (PI)')
    p.append(line(248, 140, 274, 140))
    p += box(274, 112, 58, 56, '限幅', None, '#fff7ed', ORANGE)
    p.append(line(332, 140, 352, 140))
    p.append('<circle cx="364" cy="140" r="11" fill="#ffffff" stroke="#475569" stroke-width="1.8"/>')
    p.append(text(378, 124, '+', 15, MUTED))
    p.append(line(375, 140, 398, 140))
    p += box(398, 104, 112, 72, 'ACR', '电流调节器 (PI)')
    p.append(line(510, 140, 532, 140))
    p += box(532, 104, 132, 72, '触发 / 可控整流', None, '#eef2ff', BLUE)
    p.append(line(664, 140, 686, 140))
    p += box(686, 104, 120, 72, '直流电机', None, '#f0fdf4', GREEN)
    p.append(line(806, 140, 856, 140))
    p.append(text(868, 146, 'n', 16, INK, 'start', '700'))
    # 电流反馈（内环）
    p.append(line(676, 140, 676, 208, dash='4 4', arrow=False))
    p.append(line(676, 208, 364, 208, arrow=False))
    p.append(line(364, 208, 364, 153))
    p.append(text(520, 202, '电流反馈', 12, MUTED))
    p.append(text(376, 226, '−', 15, MUTED))
    # 转速反馈（外环）
    p.append(line(830, 140, 830, 268, dash='4 4', arrow=False))
    p.append(line(830, 268, 96, 268, arrow=False))
    p.append(line(96, 268, 96, 153))
    p.append(text(480, 262, '转速反馈', 12, MUTED))
    p.append(text(108, 286, '−', 15, MUTED))
    p.append(text(470, 314, '启动时 ASR 饱和，输出限幅 = 最大电流给定，系统恒流启动', 12, MUTED))
    save('double-loop.svg', p)


# ---------- 图 2：直流电机调压机械特性 ----------
def dc_motor():
    W, H = 760, 430
    L, R, T, B = 80, 720, 70, 370
    p = [start(W, H)]
    # 坐标轴
    p.append(line(L, T, L, B, '#475569', 1.6, False))
    p.append(line(L, B, R, B, '#475569', 1.6, False))
    p.append(text((L + R) / 2, B + 34, '电磁转矩 T (N·m)', 13, MUTED))
    p.append(text(30, (T + B) / 2, '转速 n (r/min)', 13, MUTED, 'middle').replace('<text ', '<text transform="rotate(-90 30 ' + str((T + B) / 2) + ')" '))
    # 网格与刻度
    for t in range(0, 41, 10):
        x = L + (t / 40) * (R - L)
        p.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{B}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(x, B + 18, str(t), 12, MUTED))
    for n in range(0, 1601, 400):
        y = B - (n / 1600) * (B - T)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(L - 8, y + 4, str(n), 12, MUTED, 'end'))
    # 曲线：n = U/(CeΦ) - k*T，取 CeΦ=0.1467，k=1.46
    ce = 0.1467
    k = 1.46
    series = [(220, BLUE, 'U = 220 V'), (180, ORANGE, 'U = 180 V'), (140, GREEN, 'U = 140 V')]
    for U, color, label in series:
        n0 = U / ce
        pts = []
        for t in range(0, 41, 2):
            n = n0 - k * t
            x = L + (t / 40) * (R - L)
            y = B - (n / 1600) * (B - T)
            pts.append(f'{x:.1f},{y:.1f}')
        p.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
        p.append(text(R - 6, B - (n0 / 1600) * (B - T) - 10, label, 12, color, 'end', '600'))
    # 额定点
    t_rated, n_rated = 36.4, 1500 - k * 36.4
    x = L + (t_rated / 40) * (R - L)
    y = B - (n_rated / 1600) * (B - T)
    p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#ffffff" stroke="{BLUE}" stroke-width="2.5"/>')
    p.append(text(x - 8, y - 14, '额定点 (36.4 N·m, ≈1447 r/min)', 12, '#334155', 'end'))
    p.append(text(W / 2, 26, '调压调速：特性平行下移，斜率由电枢电阻决定', 15, INK, 'middle', '700'))
    save('dc-motor-curves.svg', p)


# ---------- 图 3：PID 阶跃响应 ----------
def simulate_pid(kp, ki, kd, t_end=25.0, dt=0.005):
    y = 0.0
    integ = 0.0
    prev_e = 1.0
    ts, ys = [], []
    steps = int(t_end / dt)
    for i in range(steps + 1):
        t = i * dt
        e = 1.0 - y
        de = (e - prev_e) / dt if i > 0 else 0.0
        u = kp * e + ki * integ + kd * de
        # 限幅，避免 D 项尖峰
        u = max(-5.0, min(10.0, u))
        y += (u - y) / 5.0 * dt
        integ += e * dt
        prev_e = e
        if i % 5 == 0:
            ts.append(t)
            ys.append(y)
    return ts, ys


def pid_step():
    W, H = 760, 470
    L, R, T, B = 80, 720, 82, 380
    p = [start(W, H)]
    p.append(line(L, T, L, B, '#475569', 1.6, False))
    p.append(line(L, B, R, B, '#475569', 1.6, False))
    p.append(text((L + R) / 2, B + 34, '时间 t (s)', 13, MUTED))
    p.append(text(30, (T + B) / 2, '输出 y', 13, MUTED).replace('<text ', '<text transform="rotate(-90 30 ' + str((T + B) / 2) + ')" '))
    for t in range(0, 26, 5):
        x = L + (t / 25) * (R - L)
        p.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{B}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(x, B + 18, str(t), 12, MUTED))
    for v in [0, 0.4, 0.8, 1.2]:
        y = B - (v / 1.2) * (B - T)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(L - 8, y + 4, f'{v:.1f}', 12, MUTED, 'end'))
    # 设定值
    y1 = B - (1.0 / 1.2) * (B - T)
    p.append(f'<line x1="{L}" y1="{y1:.1f}" x2="{R}" y2="{y1:.1f}" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="6 5"/>')
    p.append(text(R - 4, y1 - 8, '设定值 1.0', 12, MUTED, 'end'))
    series = [
        (2.0, 0.0, 0.0, ORANGE, 'P：Kp = 2（有静差）'),
        (2.0, 1.0, 0.0, BLUE, 'PI：Kp = 2, Ki = 1'),
        (2.0, 1.0, 1.5, GREEN, 'PID：再加 Kd = 1.5')
    ]
    for kp, ki, kd, color, label in series:
        ts, ys = simulate_pid(kp, ki, kd)
        pts = []
        for t, y in zip(ts, ys):
            x = L + (t / 25) * (R - L)
            yy = B - (max(0.0, min(1.2, y)) / 1.2) * (B - T)
            pts.append(f'{x:.1f},{yy:.1f}')
        p.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.6" stroke-linecap="round"/>')
    # 图例（底部一行，避免压住曲线和设定值线）
    for i, (_, _, _, color, label) in enumerate(series):
        lx = L + 6 + i * 220
        ly = H - 28
        p.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+26}" y2="{ly}" stroke="{color}" stroke-width="3"/>')
        p.append(text(lx + 34, ly + 4, label, 12, '#334155', 'start'))
    p.append(text(W / 2, 30, '单位阶跃响应：P / PI / PID 对一个一阶对象的控制效果', 15, INK, 'middle', '700'))
    p.append(text(W / 2, 54, '一阶对象 G(s)=1/(5s+1)，单位阶跃输入', 12, MUTED))
    save('pid-step.svg', p)


# ---------- 图 4：显存占用 ----------
def vram():
    W, H = 760, 430
    L, R, T, B = 80, 730, 86, 350
    p = [start(W, H)]
    p.append(line(L, T, L, B, '#475569', 1.6, False))
    p.append(line(L, B, R, B, '#475569', 1.6, False))
    p.append(text((L + R) / 2, B + 40, '模型参数量', 13, MUTED))
    p.append(text(30, (T + B) / 2, '显存 (GB)', 13, MUTED).replace('<text ', '<text transform="rotate(-90 30 ' + str((T + B) / 2) + ')" '))
    data = [
        ('7B', [(14, 'fp16', BLUE), (7, 'int8', CYAN), (3.5, 'int4', GREEN)]),
        ('14B', [(28, 'fp16', BLUE), (14, 'int8', CYAN), (7, 'int4', GREEN)]),
        ('70B', [(140, 'fp16', BLUE), (70, 'int8', CYAN), (35, 'int4', GREEN)])
    ]
    plot_w = R - L
    group_w = plot_w / 3
    bar_w = 44
    for gi, (name, bars) in enumerate(data):
        gx = L + gi * group_w + group_w / 2
        for bi, (val, label, color) in enumerate(bars):
            h = (val / 150) * (B - T)
            x = gx - (3 * bar_w + 2 * 10) / 2 + bi * (bar_w + 10)
            y = B - h
            p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{h:.1f}" rx="6" fill="{color}" opacity="0.92"/>')
            p.append(text(x + bar_w / 2, y - 8, (f'{val:g}'), 12, '#334155', 'middle', '600'))
        p.append(text(gx, B + 20, name, 14, INK, 'middle', '700'))
    # 图例
    for i, (label, color) in enumerate([('fp16', BLUE), ('int8', CYAN), ('int4', GREEN)]):
        lx = R - 170 + i * 62
        p.append(f'<rect x="{lx}" y="84" width="12" height="12" rx="3" fill="{color}"/>')
        p.append(text(lx + 16, 94, label, 12, '#334155', 'start'))
    p.append(text(W / 2, 30, '推理显存：权重占用（不含 KV cache）', 15, INK, 'middle', '700'))
    p.append(text(W / 2, 54, '权重只是一半：长上下文、高并发更吃 KV cache', 12, MUTED))
    save('vram.svg', p)


# ---------- 图 5：包络谱示意图 ----------
def bearing_spectrum():
    W, H = 760, 430
    L, R, T, B = 80, 730, 86, 350
    p = [start(W, H)]
    p.append(line(L, T, L, B, '#475569', 1.6, False))
    p.append(line(L, B, R, B, '#475569', 1.6, False))
    p.append(text((L + R) / 2, B + 34, '频率 (Hz)', 13, MUTED))
    p.append(text(30, (T + B) / 2, '幅值 (归一化)', 13, MUTED).replace('<text ', '<text transform="rotate(-90 30 ' + str((T + B) / 2) + ')" '))
    for f in range(0, 401, 50):
        x = L + (f / 400) * (R - L)
        p.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{B}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(x, B + 18, str(f), 12, MUTED))
    for v in [0, 0.5, 1.0]:
        y = B - (v / 1.0) * (B - T)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        p.append(text(L - 8, y + 4, f'{v:.1f}', 12, MUTED, 'end'))
    random.seed(42)
    peaks = [
        (24.67, 0.22, '#64748b', '1×转频'),
        (49.33, 0.10, '#64748b', ''),
        (74.0, 0.06, '#64748b', ''),
        (87.5, 0.45, BLUE, 'BPFO'),
        (175.0, 0.82, BLUE, '2×BPFO'),
        (262.5, 0.58, BLUE, '3×BPFO'),
        (350.0, 0.34, BLUE, '4×BPFO'),
    ]
    peak_freqs = sorted(x[0] for x in peaks)
    base = []
    for i in range(0, 801):
        f = i * 0.5
        amp = 0.015 + random.random() * 0.02
        for pf in peak_freqs:
            amp += 0.03 * math.exp(-((f - pf) ** 2) / (2 * 1.2 ** 2))
        base.append((f, amp))
    pts = []
    for f, amp in base:
        x = L + (f / 400) * (R - L)
        y = B - (min(amp, 1.0) / 1.0) * (B - T)
        pts.append(f'{x:.1f},{y:.1f}')
    p.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#cbd5e1" stroke-width="1"/>')
    for f, amp, color, label in peaks:
        x = L + (f / 400) * (R - L)
        y = B - (amp / 1.0) * (B - T)
        p.append(f'<line x1="{x:.1f}" y1="{B}" x2="{x:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="2.4"/>')
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{color}"/>')
        if label:
            p.append(text(x, y - 12, label, 12, color, 'middle', '600'))
    p.append(text(W / 2, 30, '轴承外圈故障的包络谱（示意）：BPFO 及其谐波', 15, INK, 'middle', '700'))
    p.append(text(W / 2, 54, '外圈故障 BPFO = 87.5 Hz：看谐波梳状结构，而不是单一峰值', 12, MUTED))
    save('bearing-spectrum.svg', p)


# ---------- 图 6：混淆矩阵 ----------
def confusion():
    W, H = 660, 470
    p = [start(W, H, '测试集 10000 件：真实缺陷 120 件')]
    ox, oy = 190, 100
    cw, ch = 150, 120
    cells = [
        (0, 0, 119, 'TP', '#dcfce7', '#166534', '漏检 1 件'),
        (0, 1, 1, 'FN', '#fee2e2', '#b91c1c', ''),
        (1, 0, 198, 'FP', '#ffedd5', '#9a3412', '过杀 198 件'),
        (1, 1, 9682, 'TN', '#dbeafe', '#1e3a8a', ''),
    ]
    for r, c, val, tag, fill, fg, note in cells:
        x = ox + c * cw
        y = oy + r * ch
        p.append(f'<rect x="{x}" y="{y}" width="{cw-6}" height="{ch-6}" rx="10" fill="{fill}" stroke="#ffffff" stroke-width="2"/>')
        p.append(text(x + (cw - 6) / 2, y + 52, str(val), 26, fg, 'middle', '700'))
        p.append(text(x + (cw - 6) / 2, y + 76, tag, 13, fg, 'middle', '600'))
        if note:
            p.append(text(x + (cw - 6) / 2, y + 98, note, 11, fg))
    # 列标签
    p.append(text(ox + cw / 2 - 3, 84, '判 NG（缺陷）', 13, INK, 'middle', '600'))
    p.append(text(ox + cw + cw / 2 - 3, 84, '判 OK（合格）', 13, INK, 'middle', '600'))
    # 行标签
    p.append(text(ox - 18, oy + ch / 2, '真实 NG', 13, INK, 'end', '600'))
    p.append(text(ox - 18, oy + ch + ch / 2, '真实 OK', 13, INK, 'end', '600'))
    # 指标
    p.append(text(W / 2, 372, '漏检率 = 1/120 = 0.83%　过杀率 = 198/9880 = 2.0%', 13, '#334155'))
    p.append(text(W / 2, 398, '阈值以「漏检 ≤ 0.5%」为硬约束，再在可行域内最小化 1:40 的过杀代价', 12, MUTED))
    p.append(text(W / 2, 440, '缺陷样本极少时，准确率会骗人：9682/10000 = 96.8% 全判 OK 也能拿到', 12, MUTED))
    save('confusion-matrix.svg', p)


if __name__ == '__main__':
    double_loop()
    dc_motor()
    pid_step()
    vram()
    bearing_spectrum()
    confusion()
