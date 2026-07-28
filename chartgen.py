#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读取 results.json，生成内联 SVG 图表（charts.html），供论文使用。纯标准库。"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, 'results.json'), encoding='utf-8') as f:
    R = json.load(f)

W, H, ML, MR, MT, MB = 640, 360, 60, 20, 40, 50
PW, PH = W - ML - MR, H - MT - MB


def xs_log(vals):
    logs = [math.log10(v) for v in vals]
    lo, hi = min(logs), max(logs)
    span = (hi - lo) or 1
    return lambda v: ML + (math.log10(v) - lo) / span * PW


def ylin(vmax):
    return lambda v: MT + (1 - v / vmax) * PH


def svg_line(title, xvals, series, ymax, xlabel, ylabel, xticks):
    xp = xs_log(xvals)
    yp = ylin(ymax)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Segoe UI,Arial" font-size="12">']
    s.append(f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14" font-weight="bold">{title}</text>')
    # 轴
    s.append(f'<line x1="{ML}" y1="{MT}" x2="{ML}" y2="{MT+PH}" stroke="#444"/>')
    s.append(f'<line x1="{ML}" y1="{MT+PH}" x2="{ML+PW}" y2="{MT+PH}" stroke="#444"/>')
    # y 网格
    for g in range(0, 6):
        yy = MT + g * PH / 5
        val = ymax * (1 - g / 5)
        s.append(f'<line x1="{ML}" y1="{yy}" x2="{ML+PW}" y2="{yy}" stroke="#eee"/>')
        s.append(f'<text x="{ML-6}" y="{yy+4}" text-anchor="end" fill="#666">{val:.0f}</text>')
    # x 刻度
    for v, lab in zip(xvals, xticks):
        xx = xp(v)
        s.append(f'<text x="{xx}" y="{MT+PH+18}" text-anchor="middle" fill="#666">{lab}</text>')
    s.append(f'<text x="{ML-42}" y="{MT+PH/2}" transform="rotate(-90 {ML-42} {MT+PH/2})" text-anchor="middle" fill="#666">{ylabel}</text>')
    colors = ['#2E86DE', '#E67E22', '#27AE60']
    for i, (name, vals) in enumerate(series.items()):
        c = colors[i % len(colors)]
        pts = ' '.join(f'{xp(x)},{yp(v)}' for x, v in zip(xvals, vals))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5"/>')
        for x, v in zip(xvals, vals):
            s.append(f'<circle cx="{xp(x)}" cy="{yp(v)}" r="3.5" fill="{c}"/>')
        s.append(f'<text x="{ML+PW-4}" y="{MT+14+i*16}" text-anchor="end" fill="{c}" font-weight="bold">{name}</text>')
    s.append('</svg>')
    return ''.join(s)


def svg_bar(title, labels, vals, ymax, ylabel, logy=True):
    yp = (lambda v: MT + (1 - (math.log10(v) / math.log10(ymax))) * PH) if logy else ylin(ymax)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Segoe UI,Arial" font-size="12">']
    s.append(f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14" font-weight="bold">{title}</text>')
    s.append(f'<line x1="{ML}" y1="{MT}" x2="{ML}" y2="{MT+PH}" stroke="#444"/>')
    s.append(f'<line x1="{ML}" y1="{MT+PH}" x2="{ML+PW}" y2="{MT+PH}" stroke="#444"/>')
    n = len(vals)
    bw = PW / n * 0.5
    for i, (lab, v) in enumerate(zip(labels, vals)):
        cx = ML + (i + 0.5) * PW / n
        y0 = MT + PH
        y1 = yp(v)
        col = '#27AE60' if i == 0 else '#C0392B'
        s.append(f'<rect x="{cx-bw/2}" y="{y1}" width="{bw}" height="{y0-y1}" fill="{col}"/>')
        s.append(f'<text x="{cx}" y="{y1-6}" text-anchor="middle" font-weight="bold" fill="#333">{v:,.0f}</text>')
        s.append(f'<text x="{cx}" y="{MT+PH+18}" text-anchor="middle" fill="#666">{lab}</text>')
    if logy:
        for g in range(0, 6):
            val = 10 ** (math.log10(ymax) * (1 - g / 5))
            yy = MT + g * PH / 5
            s.append(f'<text x="{ML-6}" y="{yy+4}" text-anchor="end" fill="#666">{val:.0f}</text>')
    s.append(f'<text x="{ML-42}" y="{MT+PH/2}" transform="rotate(-90 {ML-42} {MT+PH/2})" text-anchor="middle" fill="#666">{ylabel}</text>')
    s.append('</svg>')
    return ''.join(s)


e1 = R['E1_micro_latency']
e2 = R['E2_macro']
e3 = R['E3_fair']
e4 = R['E4_cache_ablation']

c1 = svg_line('E1 判定时延微基准 · key-per 自身缩放 (ns/check，对数X轴)',
              [r['K'] for r in e1],
              {'key-per': [r['keyper_ns_per_check'] for r in e1]},
              320, '有效权限集规模 K', 'ns/check',
              [str(r['K']) for r in e1])

c2 = svg_line('E2 千级权限宏基准 · 判定时延 (ns/check，对数X轴)',
              [r['N'] for r in e2],
              {'key-per': [r['ns_per_check'] for r in e2]},
              420, '权限总数 N', 'ns/check',
              [str(r['N']) for r in e2])

c3 = svg_bar('E3 公平对比 · 单次判定时延 (ns/check，越低越好)',
             ['KP 仅授权', 'RBAC 仅授权', 'KP 含forbid', 'RBAC 含deny'],
             [e3['scenario_A_same_work']['keyper_grant_only_ns'],
              e3['scenario_A_same_work']['rbac_grant_only_ns'],
              e3['scenario_B_same_capability']['keyper_full_ns'],
              e3['scenario_B_same_capability']['rbac_with_deny_ns']],
             400, 'ns/check', logy=False)

c4 = svg_bar('E4 缓存消融 · 单次判定时延 (ns/check，对数Y轴)',
             ['热(有缓存)', '冷(无缓存)'],
             [e4['warm_ns_per_check'], e4['cold_ns_per_check']],
             1e5, 'ns/check（对数）', logy=True)

html = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>P-001 key-per 实验结果图表</title>
<style>body{{font-family:Segoe UI,Arial;margin:24px;background:#fafafa}}
.card{{background:#fff;border:1px solid #e3e3e3;border-radius:8px;padding:12px;margin:14px 0;box-shadow:0 1px 3px rgba(0,0,0,.06)}}
h1{{font-size:18px}} .meta{{color:#666;font-size:13px}}</style></head>
<body>
<h1>P-001 key-per 标签式鉴权方案 · 实验图表</h1>
<p class="meta">合成数据基准（隔离沙箱，零真实数据）· 数据见 results.json<br>
E3 公平对比：场景A 同工作量（均仅授权）双方同速；场景B 同能力（均含负权限）key-per 与 RBAC-with-deny 同量级<br>
E4 缓存加速比 = {e4['speedup_x']}x（冷 {e4['cold_ns_per_check']:.0f} ns/check → 热 {e4['warm_ns_per_check']:.0f} ns/check）</p>
<div class="card">{c1}</div>
<div class="card">{c2}</div>
<div class="card">{c3}</div>
<div class="card">{c4}</div>
</body></html>"""

with open(os.path.join(HERE, 'charts.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('charts.html 已生成')
