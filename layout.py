from html import escape as e
import re
import math

ICONS = {
    "hormone": '<path d="M3 8l5-3 5 3v6l-5 3-5-3zM13 8l5-3 4 3v6l-5 3-4-3M8 5V2m9 15v4M5.5 9.5v3M18 8l1.5 1"/>',
    "neuro": '<circle cx="12" cy="12" r="2.4"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M5 5l2.8 2.8M16.2 16.2L19 19M19 5l-2.8 2.8M7.8 16.2L5 19"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21.2l8.8-8.8a5.5 5.5 0 0 0 0-7.8z"/>',
    "pill": '<path d="M10.5 20.5l-7-7a5 5 0 0 1 7-7l7 7a5 5 0 0 1-7 7z"/><path d="M8.5 8.5l7 7"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12h6M12 9v6"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 16h9"/>',
    "flame": '<path d="M12 22c4.4 0 7-2.8 7-7 0-3.2-2-5.4-4-7.2-.5 1.8-1.7 2.8-2.7 3.2C12.8 7 11.2 4 8.8 2 9 5.2 7 7.8 5.8 10.4 4.8 12.2 5 14.2 5 15c0 4.2 2.6 7 7 7z"/>',
    "interaction": '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="18" r="2"/><path d="M12 7l-5 9M12 7l5 9M7 18h10"/>',
    "reaction": '<path d="M12 2v5M8 7h8M9 11h6M10 15h4M11 19h2"/><path d="M6 22h12"/>',
    "dose": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "structure": '<path d="M12 2l8 4.5v9L12 20l-8-4.5v-9L12 2z"/><path d="M12 8v8M8.5 10l7 4M15.5 10l-7 4"/>',
    "law": '<path d="M12 3v18M5 7h14M7 7l-4 7h8L7 7zM17 7l-4 7h8l-4-7z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "scan": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    "bell": '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "theme": '<path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5 8.5 8.5 0 1 0 20.5 14.2z"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12v7c0 1.7 3.6 3 8 3s8-1.3 8-3v-7"/>',
    "grid": '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 20v-4h-4"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 21l-3-3-9.7-9.7a4 4 0 0 0-5-5L6 5.5 3.5 8 6 10.5l2.5-2.5z"/>',
}

CAT_ICON = {"呼吸系统":"wind","神经系统": "neuro", "抗过敏": "shield", "解热镇痛": "heart", "镇痛抗炎": "pill", "天然化合物": "flask"}
CAT_LABEL = {"神经系统": "神经系统药物", "抗过敏": "抗过敏药物", "解热镇痛": "解热镇痛药", "镇痛抗炎": "镇痛抗炎药", "天然化合物": "天然化合物"}
CAT_SHORT = {"天然化合物": "天然产物"}
TOOL_LINKS = [
    ("interactions.html", "不能共用的物质", "risk"),
    ("reports.html","药物报告","file"),
    ("tools.html#curves", "曲线查询", "curve"),
    ("tools.html#dose", "剂量换算", "dose"),
    ("tools.html#structure", "化学结构查询", "structure"),
    ("tools.html#law", "法规与管制", "law"),
]


def icon(name, cls=""):
    body = ICONS.get(name, ICONS["flask"])
    return f'<svg class="ico {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'


def cat_icon(c):
    return CAT_ICON.get(c, "flask")


def cat_label(c):
    return CAT_LABEL.get(c, c)


def cat_count(c):
    return sum(a["category"] == c for a in items)


def structure(a):
    file = a.get("image","") or a["url"][6:-5] + ".png"
    if not (ROOT / "assets" / file).is_file(): file=file[:-4]+".svg"
    if not (ROOT / "assets" / file).is_file():
        return icon("structure","chem-icon")
    return f'<img class="structure" src="{e(file)}" alt="{e(a["title"])}二维结构">'


def formula(a):
    return re.sub(r"(\d+)", r"<sub>\1</sub>", e(a.get("formula", "")))


def intro(a):
    return '<a class="common" href="' + a["url"] + '">' + structure(a) + '<strong>' + e(a["title"]) + '</strong><small>' + e(a.get("english", "")) + '</small></a>'


def mobile_categories():
    return "".join(
        f'<a class="cat-card" href="{href(c, "category")}"><span class="cat-card-icon">{icon(cat_icon(c))}</span><b>{e(CAT_SHORT.get(c, c))}</b><small>{cat_count(c)}</small></a>'
        for c in cats
    )


def _hex(cx, cy, r=27):
    pts = []
    for k in range(6):
        a = math.pi / 3 * k
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def hero_art():
    centers = []
    for row, y in enumerate([34, 80, 126]):
        offset = 0 if row % 2 == 0 else 25
        for col in range(4):
            centers.append((40 + offset + col * 50, y))
    polys = "".join(f'<polygon points="{_hex(x, y)}"/>' for x, y in centers)
    return f'<svg class="hero-art" viewBox="0 0 260 180" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.2">{polys}</g></svg>'


def search_bar():
    return (
        '<form class="search-form" id="search-form" role="search">'
        '<span class="search-ico">' + icon("search") + '</span>'
        '<input id="search" type="search" placeholder="搜索名称、英文名、CAS 号或关键词" aria-label="搜索物质">'
        '<button class="search-btn" type="submit">' + icon('search') + '搜索</button>'
        '<button type="submit" class="scan-ico" aria-label="搜索">' + icon("scan") + '</button>'
        '</form><div id="matches" class="search-matches"></div>'
    )


def stat_card(ico, value, label, text=False):
    cls = ' class="stat-text"' if text else ""
    return f'<div class="stat"><span class="stat-ico">{icon(ico)}</span><div><strong{cls}>{value}</strong><small>{label}</small></div></div>'


def homepage():
    hot_slugs = ["caffeine", "ibuprofen", "pregabalin", "lacosamide", "paracetamol", "diphenhydramine"]
    hot = []
    for slug in hot_slugs:
        a = next((x for x in items if x["url"] == "entry-" + slug + ".html"), None)
        if a:
            hot.append(link(a["url"], a["title"], "hot-tag"))
    hot_html = "".join(hot)

    common_order = ["caffeine", "ibuprofen", "pregabalin", "paracetamol", "lacosamide", "diphenhydramine", "amantadine", "memantine"]
    common_items = []
    for slug in common_order:
        a = next((x for x in items if x["url"] == "entry-" + slug + ".html"), None)
        if a:
            common_items.append(a)
    seen = {a["url"] for a in common_items}
    common_items += [a for a in items if a["url"] not in seen]
    common_html = "".join(intro(a) for a in common_items[:8])

    quick_items = [
        ("journal.html", "用药记录", "clock"),
        ("reports.html", "药物报告", "file"),
        ("tools.html#structure", "分子结构查询", "structure"),
        ("tools.html#dose", "剂量与换算工具", "dose"),
        ("tools.html#law", "法规与管制状态", "law"),
    ]
    quick_html = "".join(
        f'<a class="quick-link" href="{u}">{icon(i)}<span>{e(t)}</span><span class="quick-arrow">›</span></a>'
        for u, t, i in quick_items
    )

    section_count = sum(len(a["sections"]) for a in items)
    stats_html = "".join([
        stat_card("database", str(len(items)), "收录物质"),
        stat_card("grid", str(len(cats)), "物质分类"),
        stat_card("file", str(section_count), "资料条目"),
        stat_card("refresh", "本地资料", "支持离线查阅", text=True),
    ])

    return (
        '<div class="hero homehero">'
        '<div class="hero-copy">'
        '<h1><span class="desktop-only">药物与化学物质百科</span><span class="mobile-only">物质百科数据库</span></h1>'
        '<p><span class="desktop-only">物质资料 · 药理机制 · 药代动力学 · 安全性 · 相互作用</span><span class="mobile-only">药物 · 化学物质 · 药理机制 · 安全信息</span></p>'
        + search_bar() +
        '<div class="hot"><b>热门搜索：</b>' + hot_html + '</div>'
        '</div>' + molecules() + hero_art() + '</div>'
        '<section class="mobilecats"><div class="section-head"><h2>物质分类</h2><a href="categories.html">全部分类 ›</a></div><div class="cat-scroll">' + mobile_categories() + '</div></section>'
        '<div class="home-grid">'
        '<div class="home-main">'
        '<section class="common-section"><div class="section-head"><h2>' + icon("flame") + '常用物质</h2><a href="library.html"><span class="desktop-only">查看更多</span><span class="mobile-only">更多</span> ›</a></div><div class="common-grid">' + common_html + '</div></section>'
        '<section class="recent-section"><div class="section-head"><h2>' + icon("clock") + '最近查询</h2><button id="clear" class="text-btn" type="button"><span class="desktop-only">清空记录</span><span class="mobile-only">清空</span> ›</button></div><div id="recent" class="recent-list"></div></section>'
        '</div>'
        '<div class="home-side">'
        '<section class="feature interaction-card" id="interaction-card"><span class="feature-ico">' + icon("link") + '</span><h2>不能共用的物质</h2><p>查询禁忌组合、合用警示和监测要求</p><a class="feature-btn" href="interactions.html">立即查询 ' + icon("arrow") + '</a></section>'
        '<section class="quick-section"><div class="section-head"><h2>' + icon("bolt") + '快速入口</h2></div><div class="quick-list">' + quick_html + '</div></section>'
        '</div></div>'
        '<div class="stats">' + stats_html + '</div>'
    )


ICONS.update({
"curve":'<path d="M2 18l6-12 7 11 7-14"/><circle cx="2" cy="18" r="1.4"/><circle cx="8" cy="6" r="1.5"/><circle cx="15" cy="17" r="1.5"/><circle cx="22" cy="3" r="1.5"/>',
"link":'<path d="M10 14a5 5 0 0 0 7 .2l3.5-3.5A5 5 0 0 0 13.4 3.6L11 6m3 4a5 5 0 0 0-7-.2l-3.5 3.5A5 5 0 0 0 10.6 20.4L13 18"/>',
"pill":'<path d="M4 12 12 4A5.65 5.65 0 1 1 20 12L12 20A5.65 5.65 0 1 1 4 12ZM8 8l8 8"/>',
"neuro":'<path d="M12 5a3 3 0 0 0-6-1q-4 2-3 6-3 5 2 7 1 5 7 3V5a3 3 0 0 1 6-1q4 2 3 6 3 5-2 7-1 5-7 3M8 8l-1-3m-4 5 4 1m-2 6q0-3 3-3m8-6 1-3m4 5-4 1m2 6q0-3-3-3"/>',
"wind":'<path d="M3 12h15a4 4 0 1 0-4-4M3 8h5a3 3 0 1 0-3-3m-2 11h11a3 3 0 1 1-3 3"/>',
"stack":'<path d="m2 7 10-5 10 5-10 5L2 7Zm0 5 10 5 10-5M2 17l10 5 10-5"/>',
"star":'<path d="m12 2 3.2 6.5 7.2 1-5.2 5.1 1.2 7.2-6.4-3.4-6.4 3.4 1.2-7.2-5.2-5.1 7.2-1z"/>',
"share":'<circle cx="6" cy="12" r="3"/><circle cx="18" cy="5" r="3"/><circle cx="18" cy="19" r="3"/><path d="m9 11 6-4m-6 6 6 4"/>',
"risk":'<path d="M12 3 1 21h22L12 3Zm0 6v5m0 3v1"/>',
"filter":'<path d="M2 4h20l-8 9v8l-4-2v-6Z"/>',
"sun":'<circle cx="12" cy="12" r="5"/><path d="M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1 1m14 14 1 1M4 20l1-1M19 5l1-1"/>',
"bars":'<path d="M4 21v-6m5 6V9m5 12V4m5 17V1" stroke-width="3"/>'
})
def molecules():
    nodes=[(32,125,13),(92,96,17),(110,39,12),(162,75,16),(224,69,13),(257,123,21),(145,137,13),(242,5,20),(325,90,15)]
    lines=''.join(f'<path d="M{nodes[i][0]} {nodes[i][1]}L{nodes[j][0]} {nodes[j][1]}"/>' for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(3,6),(4,7),(5,8)])
    return '<svg class="molecule" viewBox="0 0 300 170"><defs><radialGradient id="orb" cx=".32" cy=".24" r=".8"><stop stop-color="#a2eaff"/><stop offset=".3" stop-color="#439ff6"/><stop offset=".86" stop-color="#0067cb"/><stop offset="1" stop-color="#50bcff"/></radialGradient></defs><g stroke="#398de9" stroke-width="6">'+lines+'</g>'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orb)"/>' for x,y,r in nodes)+'</svg>'
def wave():
    strokes=''.join(f'<path d="M0 78 C120 35 144 {187-i*2} 312 {66+i} S480 {150-i*3} 730 {61+i}" opacity="{.85 if i==0 else .13}" stroke-width="{2.2 if i==0 else 1}"/>' for i in range(-12,20))
    return f'<svg class="wave" viewBox="0 0 730 180" preserveAspectRatio="none"><defs><linearGradient id="flow"><stop stop-color="#085dff" stop-opacity="0"/><stop offset=".26" stop-color="#008cff"/><stop offset=".4" stop-color="#00eaff"/><stop offset=".6" stop-color="#0065ff"/><stop offset="1" stop-color="#135cff" stop-opacity="0"/></linearGradient></defs><g fill="none" stroke="url(#flow)">{strokes}</g></svg>'
def hero(title,sub):
    return '<div class="hero"><h1>'+e(title)+'</h1><p>'+e(sub)+'</p></div>'
def side_link(u,t,i,active=False,extra=""):
    return f'<a class="side-link {"on" if active else ""}" href="{u}">{icon(i)}<span>{e(t)}</span>{extra}</a>'
def shell(path,title,content,mode):
    art=mode=="article"
    cat=mode=="catalogue"
    nav=[("index.html","首页","home"),("library.html","物质库","stack"),("categories.html","分类","grid"),("tools.html#curves","曲线查询","curve"),("tools.html","工具","dose"),("about.html","关于","info")]
    visible_nav=[nav[0],nav[1],nav[2],("reports.html","药物报告","file"),("interactions.html","合用风险","risk"),("journal.html","用药记录","clock"),nav[4]]
    top=''.join(f'<a class="{"active" if u==path or (u=="reports.html" and mode=="reports") or (u=="library.html" and (art or cat)) else ""}" href="{u}">{icon(i)}{t}</a>' for u,t,i in visible_nav)
    brand='<a class="brand" href="index.html"><i class="brandmark"></i><span class="brandtext"><b>MY<span>DOSE</span></b><small>药物与化学物质百科</small></span></a>'
    drawer='<div class="drawer">'+brand+'<button id="menu-close" aria-label="关闭菜单">'+icon("close")+'</button></div>'
    drawer+='<div class="drawer">'+side_link("index.html","首页","home")+side_link("library.html","物质库","stack")+'</div>'
    drawer+=side_link("journal.html","用药记录","clock",mode=="journal","").replace('class="side-link','class="side-link journal-shortcut')
    if mode=="home":drawer+=side_link("index.html","首页","home",True)
    if art:
        side=''.join(side_link(u,t,i,t=='物质库') for u,t,i in [nav[1],("categories.html","分类浏览","grid"),nav[3],TOOL_LINKS[0],TOOL_LINKS[1],("tools.html","工具与计算","dose")])
        side+='<h4>知识导航</h4>'+''.join(side_link('#s'+str(i),label,section_icon(label)) for i,(label,_) in enumerate(next(x['sections'] for x in items if x['url']==path)) if label in ('药理学','主观感受','药代动力学','不良反应与风险','参考资料'))
        side+=side_link('tools.html#dose','剂量换算','law')+'<div class="dna"></div>'
    else:
        side=side_link("index.html","首页","home") if not cat and mode!="home" else ""
        side+='<h4>'+icon('stack')+'物质分类</h4>'
        side+=''.join(side_link(href(c,'category'),c if cat else cat_label(c),cat_icon(c),c==title,f'<small>{cat_count(c) if cat else "›"}</small>') for c in cats)
        if not cat: side+='<h4>功能工具</h4>'+''.join(side_link(*t) for t in TOOL_LINKS)
    footer='<div class="mobile-actions">'+''.join(side_link(*x) for x in [nav[2],*([TOOL_LINKS[0],TOOL_LINKS[1]] if cat else []),nav[4],("favorites.html","我的收藏","star"),nav[5]])+'</div>'
    bottom='<nav class="bottom">'+''.join(f'<a href="{u}">{icon(i)}{t}</a>' for u,t,i in [nav[0],nav[1],nav[2],nav[4],('favorites.html','我的','user')])+'</nav>' if cat else ''
    if mode=="home":
        content=content.replace('<div class="home-grid">','<a class="diary-banner" href="journal.html">'+icon("clock")+' 用药记录 <span>打开日志 ›</span></a><div class="home-grid">')
    return f"""<!doctype html><html lang="zh-CN" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · MYDOSE</title><link rel="stylesheet" href="style.css"><script defer src="index-data.js"></script><script defer src="app.js"></script></head>
<body class="{mode}"><header class="topbar"><button id="menu" aria-label="打开菜单">{icon('menu')}</button>{brand}<nav class="topnav">{top}</nav>
<div class="actions"><button class="lookup" type="button" aria-label="站内搜索" aria-haspopup="dialog">{icon('search')}</button>
<button id="bell" aria-label="公告">{icon('bell')}</button><a class="profile" href="favorites.html" aria-label="我的收藏">{icon('user')}</a></div></header>
<div id="menu-overlay"></div><div class="shell"><aside id="sidebar">{drawer}{side}{footer}</aside><main>{content}{disclaimer()}</main></div>{bottom}
<dialog id="source-dialog" aria-labelledby="source-title" class="reader-modal">
<div class="reader-head"><h2 id="source-title">{icon("file")}资料出处</h2><form method="dialog"><button aria-label="关闭出处">×</button></form></div>
<div id="source-context"></div><p id="source-summary"></p><p id="source-hint"></p>
<div class="source-card"><b id="source-domain"></b><input id="source-url" readonly aria-label="来源地址"><button type="button" class="primary" id="source-copy">复制地址</button><span id="copy-note" role="status"></span></div>
</dialog>
<dialog id="quick-search" aria-labelledby="quick-title" class="reader-modal">
<div class="reader-head"><h2 id="quick-title">{icon("search")}站内搜索</h2><form method="dialog"><button aria-label="关闭搜索">×</button></form></div>
<input type="search" id="quick-input" aria-label="搜索全部物质" placeholder="名称、英文名、CAS 号、分子式或标签">
<div id="quick-results" class="search-matches"></div></dialog>
<dialog id="notice"><form method="dialog"><button aria-label="关闭">×</button></form><h2>站点公告</h2><p>当前收录 {len(items)} 种物质，{len(cats)} 个分类。收藏和最近查询仅保存在此浏览器。</p><p>本百科供学习查阅，请按具体制剂核对说明书。图表不能用于确定个人剂量或补药时间。</p></dialog></body></html>"""

def crumb(*labels):
    return '<div class="crumb"><a href="index.html" aria-label="首页">'+icon("home")+'</a> › '+link("library.html","物质库")+' › '+' › '.join(labels)+'</div>'
def section_icon(s):
    return {'物质简介':'file','物质特性':'flask','药理学':'neuro','主观感受':'heart','药代动力学':'bars','相互作用':'interaction','不良反应与风险':'risk','法律地位':'law','制剂说明':'pill','剂量分级':'dose','参考资料':'file','浓度数据':'curve'}.get(s,'file')
def metadata(a):
    return '<span class="metadata">'+'<i></i>'.join(x for x in ['<span>'+formula(a)+'</span>' if a.get('formula') else '',e(a["mass"])+" g/mol" if a.get("mass") else "",'CAS '+e(a['cas']) if a.get('cas') else ""] if x)+'</span>'
def chips(a):
    return (link(href(a['category'],'category'),a['category'],'pill category') if a['category'] in cats else '')+''.join(map(pill,a['tags']))
def grade_caption(a):
    if a.get('reference_rows'):return '按 60 kg 成人折算'
    if a.get('grades'):return a.get('grade_scope','原研究分组')
    return '不适用' if a['industrial'] else '暂无 60 kg 分组'

def route_table(a,compact=False):
    names={'鼻用':'鼻腔给药','鼻吸':'鼻腔给药','鼻内':'鼻腔给药','直肠':'直肠给药','肛门':'直肠给药',
           '静脉':'静脉注射','肌内':'肌内注射','皮下':'皮下注射'}
    grades=a.get("grades",{})
    refs=a.get("reference_rows",{})
    known=products.get(a.get("english"),{})
    canonical=lambda n:names.get(n,n)
    by_name={canonical(n):n for n in grades}
    if len(by_name)!=len(grades):raise ValueError("给药途径别名重复："+a['title'])
    injections=[n for n in by_name if n.endswith("注射")]
    order=["口服","鼻腔给药",*(injections or ["注射"]),"直肠给药"]
    order.extend(n for n in by_name if n not in order)
    catalog={canonical(n) for n in known}
    rows=[]
    for route in order:
        key=by_name.get(route)
        sub=route.endswith("注射") and route!="注射"
        label="注射" if sub else route
        heading=e(label)+(f'<small>{e(route[:-2])}</small>' if sub else '')
        if key:
            values=grades[key]
            cells=[]
            for i,value in enumerate(values):
                text=e(value or '—')
                if key in refs:
                    text=f'<b>{e(refs[key][i])}</b><small>{text}</small>'
                cells.append(f'<td>{text}</td>')
            content=''.join(cells)
        else:
            listed=route in catalog or route=="注射" and any(n.endswith("注射") for n in catalog)
            status="不适用" if a["industrial"] else "有制剂记录，暂无分级" if listed else "未收录分级数据"
            content=f'<td class="no-profile" colspan="3">{status}</td>'
        rows.append(f'<tr><th scope="row">{heading}</th>{content}</tr>')
    columns=a.get('grade_titles',['轻度','中度','重度'])
    titles="".join('<th scope="col">'+e(v)+'</th>' for v in columns)
    if a["industrial"]:
        note="本条目收录化工与暴露资料，不提供人体用量分级。"
    elif grades:
        note=a.get("grade_note","仅表示研究分组。")
        if not refs:note+=" 原文未按 60 kg 分组。"
    else:
        note="尚无可核实的分级数据。列出途径不表示适用，不能用制剂规格或其他途径的剂量推算。"
    basis=link(a["grade_source"],"分级依据") if grades else ""
    foot=f'<div class="grade-ref">{basis}<span>仅供研究查阅</span></div>' if basis else ""
    table=f'<div class="routes"><table aria-label="{e(a["title"])}给药途径与研究分组"><thead><tr><th scope="col">摄入方式</th>{titles}</tr></thead><tbody>{"".join(rows)}</tbody></table><small>{e(note)}</small>{foot}</div>'
    if compact:
        return '<details class="route-toggle" style="grid-column:1/-1"><summary><span>剂量分级</span><small>'+e(grade_caption(a))+'</small></summary>'+table+'</details>'
    return table

def product_details(a):
    cards=[]
    for name,v in products.get(a.get("english"),{}).items():
        url='https://api.fda.gov/drug/ndc.json?search=product_ndc:%22'+v['ndc']+'%22'
        unit={"TABLET":"片","CAPSULE":"粒","PATCH":"贴","FILM":"膜"}.get(v["form"].split(",")[0])
        amount=v["strength"]
        if unit and amount.endswith("/1"):amount=amount[:-2]+"/"+unit
        cards.append(f'<li><b>{e(name)}</b><span>{e(amount)}<small>{e(v["ingredient"])} · {e(v["form"])}</small></span>{link(url,v["ndc"])}</li>')
    if not cards:return ""
    return '<details><summary>'+icon("pill")+'制剂规格与出处</summary><ul class="ndc-list">'+''.join(cards)+'</ul><div class="tip">美国单成分制剂样例，规格不代表单次用量。</div></details>'

def detail(a):
    src=a.get('label_source')
    head=crumb(link(href(a['category'],'category'),a['category']),e(a['title'])) if a["category"] in cats else crumb(e(a['title']))
    head+=f"""<section id="entry" class="panel" data-url="{a['url']}">{wave()}
    <div class="portrait">{structure(a)}</div><div class="names"><h1>{e(a['title'])}</h1><p>{e(a.get('english',''))}</p>
    <div>{chips(a)}</div>{metadata(a)}</div>
    <div class="options"><button id="star" aria-label="收藏">{icon("star")}<span>收藏</span></button><button id="share" aria-label="分享">{icon('share')}<span>分享</span></button><button id="expand" aria-label="展开全部章节">•••</button></div>
    <div class="abstract">{e(a['summary'])}</div></section>"""
    panels=''
    dose_levels=route_table(a)
    primary_reference=a.get('grade_source') or src
    if a.get("product") or dose_levels:
        panels+='<section class="panel dose"><h2>'+icon('pill')+'剂量与给药资料'+(link(primary_reference,'资料出处') if primary_reference else '')+'</h2>'
        if dose_levels:
            panels+=f'<details open><summary>{icon(section_icon("剂量分级"))}剂量分级 <small>（{e(grade_caption(a))}）</small></summary>{dose_levels}</details>'
        if a.get('product'):
            facts=[('制剂名称',a["product"]),('给药途径',a.get('route','—')),('制剂规格',a.get('strength','—')),('研究条件',a.get('condition','—'))]
            panels+=f'<details><summary>{icon("pill")}{e(a.get("route","制剂"))} <small>（参考制剂）</small></summary><div class="facts">'+''.join(f'<div>{t}<b>{e(v)}</b></div>' for t,v in facts)+'</div><div class="tip">'+icon('info')+'规格表示制剂含量，不代表个人用量。</div></details>'
        panels+=product_details(a)
        for label in ('物质特性','相互作用','不良反应与风险'):
            for title,html in a["sections"]:
                if label==title:
                    panels+=f'<details><summary>{icon(section_icon(title))}{title}</summary><div class="prose">{html}</div></details>'
        panels+='</section>'
    if 'points' in a or 'half' in a or 'peak' in a:
        panels+=f"""<section class="panel chart"><h2>{icon('curve')}{"药物曲线" if a.get("points") or (a.get("peak") and a.get("half") and a.get("route") in ("口服","鼻腔给药","经皮")) else "消除曲线" if a.get("half") else "达峰区间"}<small>{'（'+e(a['route'])+'）' if a.get('route') else ''}</small>
        <button id="clock" aria-label="调整时间起点">{icon('clock')}<span></span> ﹀</button></h2>
        <div id="timebox" hidden><label>时间起点 <input type="datetime-local" id="origin"></label><button id="now">跟随现在</button></div>
        <div class="plot"><div id="graph"></div><div id="metrics"></div></div><div class="note" id="notes"></div></section>"""
    elif not a["industrial"]:
        panels+=f'<section class="panel chart empty-chart"><h2>{icon("curve")}药物曲线</h2><div>尚无可核实的药代参数或实测浓度。<br>该条目暂不绘制推测曲线。</div></section>'
    if src and not a.get('grades') and urlsplit(src).hostname in ("en.wikipedia.org","zh.wikipedia.org") and dose_levels:
        panels=panels.replace('</h2>', '</h2><div class="citation-warning">本条目标注的来源为维基百科，曲线参数待核实，请勿据此用药。</div>',1)
    if panels: head+='<div class="pair">'+panels+'</div>'
    subjective_note='<div class="tip">'+icon('info')+'主观感受来自个人报告或公开资料，个体差异很大，不构成疗效、安全性或用药建议。</div>' if any(title=='主观感受' for title,_ in a['sections']) else ''
    body=''.join(f'<details class="chapter" id="s{i}"><summary>{icon(section_icon(title))}{e(title)}</summary><div class="prose">{(subjective_note if title=="主观感受" else "")}{html}</div></details>' for i,(title,html) in enumerate(a['sections']) if title!='剂量分级')
    if not a["industrial"]:
        head+='<a class="diary-banner article-log" href="journal.html?add='+a["url"]+'">'+icon("clock")+"记录"+e(a['title'])+'<span>＋ 新增记录</span></a>'
    return head+body+related(a)+'<div class="notice">'+icon('info')+'<b>提示</b>药代参数来自特定制剂或研究，仅供学习。曲线不能预测个人药效、补药时间或安全剂量。</div>'
def listing(title,selected):
    subset=sorted({t for a in selected for t in a['tags']})
    rows=''
    for a in selected:
        rows+=f"""<article class="result" data-tags="{e(json.dumps(a['tags']))}" data-title="{e(a['title'])}" data-mass="{e(a.get('mass','0'))}">
<a class="sketch" href="{a['url']}">{structure(a)}</a><div class="rowname"><h3>{link(a['url'],a['title'])}</h3>{chips(a)}
{metadata(a)}</div><p>{e(a['summary'])}</p>{link(a['url'],'›','go')}{route_table(a,True)}</article>"""
    counts=''.join(f'<label><input type="checkbox" value="{e(t)}">{e(t)} ({sum(t in a["tags"] for a in selected)})</label>' for t in subset)
    txt='、'.join(subset[:4])
    about={'神经系统':'影响神经系统功能的药物，涵盖运动障碍、癫痫、认知障碍与神经病理性疼痛。','天然化合物':'自然界中存在的化学物质，按分子结构与药理机制整理。','物质库':'按分类、分子结构或药理标签浏览全部条目。'}.get(title,selected[0]['summary'] if selected else '')
    if title in topics:about=topics[title][1]
    trail=crumb(e(title)) if title!="物质库" else '<div class="crumb"><a href="index.html" aria-label="首页">'+icon("home")+'</a> › 物质库</div>'
    return trail+f"""<div class="catalog"><div><section class="panel category-hero">{wave()}{icon(cat_icon(title))}
<div><h1>{e(title)}</h1><small>共 {len(selected)} 种物质</small><p>{e(about)}</p></div></section>
<div class="catalog-search">{icon("search")}<input type="search" id="within" placeholder="在当前列表搜索名称、CAS 号或标签" aria-label="在当前列表搜索"><span id="found-count" role="status"></span></div>
<div class="switch"><button id="list" class="on">{icon('grid')}物质列表</button><button id="atlas">{icon('structure')}图谱视图</button>
<button id="filter-open">{icon("filter")}筛选</button><select id="order" aria-label="排序"><option>默认排序</option><option>中文名称</option><option>分子量升序</option></select></div>
<div id="active-filters"></div><div id="rows" data-all="{str(title!='物质库').lower()}">{rows}</div><div id="pager"></div></div>
<div class="rail"><section class="panel overview"><h2>{icon(cat_icon(title))}分类概览</h2><b>{e(title)}</b><p>{e(about)}</p>
<div class="counts"><div>{icon('flask')}<b>{len(selected)}</b>收录物质</div><div>{icon('file')}<b>{len(subset)}</b>相关标签</div></div></section>
<div id="filter-shade" hidden></div><form class="panel" id="filters"><h2><button type="button" id="dismiss" aria-label="关闭筛选">×</button>{icon('filter')}快捷筛选</h2><details open><summary>药理标签</summary><input id="tag-find" type="search" placeholder="查找标签" aria-label="查找标签"><div class="tag-choices">{counts}</div></details>
<details><summary>资料类型</summary><label><input id="graded" type="checkbox">有研究剂量分组</label><label><input id="curve-data" type="checkbox">有药代图表</label><label><input id="observed" type="checkbox">含实测浓度</label><label><input id="kinetics" type="checkbox">含半衰期</label></details>
<div><button type="reset">重置</button><button type="submit" class="primary">应用筛选</button></div></form></div></div>"""
def tools_page():

    curves=''.join(link(a["url"]+'#clock',a['title']+(' · 实测' if a.get('points') else ''),'pill') for a in items if a.get("points") or a.get("half") or a.get("peak"))
    return hero("工具与计算","查阅药品资料与换算质量单位")+f"""
    <section class="panel utility" id="interaction"><h2>{icon("risk")}合用风险</h2><p>按物质名称或风险等级查阅公开说明书。</p>
    {link("interactions.html","不能共用的物质 ›")}　{link("reports.html","药物报告 ›")}</section>
    <section class="panel utility"><h2>{icon("clock")}用药记录</h2><p>在本机保存用药、感受和体重，按日期回看。</p>{link("journal.html","打开日志 ›")}</section>
    <section class="panel utility" id="dose-research"><h2>{icon("dose")}剂量分组</h2><p>分组来自特定人群的研究和指南。研究组别不表示个人体验强度或安全范围。</p>{link("library.html?show=graded","查看有分组依据的条目 ›")}</section>
    <section class="panel utility" id="curves"><h2>{icon('curve')}曲线查询</h2>{curves}</section>
    <section class="panel utility" id="dose"><h2>{icon('dose')}质量单位换算</h2><input type="number" id="amount" min="0" value="1" step="any" aria-label="质量"> <select id="unit" aria-label="质量单位"><option>mg</option><option>g</option><option>μg</option></select><p id="converted"></p></section>
    <section id="structure" class="panel utility"><h2>{icon('structure')}分子结构查询</h2>{search_bar()}</section>
    <section id="law" class="panel utility"><h2>{icon("law")}法规与管制状态</h2><p>不同地区与制剂的管理要求可能不同，请核对所在地最新公告。</p>{link("https://www.nmpa.gov.cn/","国家药品监督管理局 · 查看出处")}</section>"""
def about_page():
    return hero("关于 MYDOSE","药物与化学物质百科")+"""<section class="panel utility"><h2>数据说明</h2>
<p>各条目的分子信息、制剂参数和人体研究记录分别标明来源。规格不等于服用剂量，研究个体的浓度变化也不能套用于他人。</p>
<h2 id="model">如何看曲线</h2>
<p>实测图原样连接采样点，采样点之间没有测量值。口服及有相应研究的鼻腔给药条目同时有达峰时间与半衰期时，采用一室一级吸收和消除模型，纵轴按峰值归一化。区间采用中点作示意，达峰时间范围用浅蓝色带表示。模型不考虑多次用药、个体差异、活性代谢物或多室分布，不能当作实测血药浓度或药效。</p>
<p>经皮贴剂同时提供达峰时间、半衰期和贴敷时长时，按“吸收至达峰、贴敷期间维持、取下后按半衰期消除”的简化示意绘制。该示意不代表所有经皮制剂的真实释放曲线，也不替代实测浓度。</p>
<p>只有半衰期时仅示意消除过程，只有达峰时间时仅显示达峰区间。横轴从设备当前时间或手动选择的时间开始，跨天标日期。图上时间不会被当作个人服药记录。</p>
<button type="button" class="source-btn" data-source="https://pmc.ncbi.nlm.nih.gov/articles/PMC11579191/" aria-haspopup="dialog">口服吸收与消除模型出处</button></section>"""
