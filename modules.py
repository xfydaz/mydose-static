"""从两张 Markdown 表格生成报告与合用风险。由 build.py 在布局加载后执行。"""
from urllib.parse import urlsplit

topics={
    "迷幻剂":("sun","可显著改变感知、情绪及时间体验的物质。"),
    "抑制剂":("theme","按中枢抑制和镇静风险归组，具体作用机制与适应证各不相同。"),
    "兴奋剂":("bolt","可提高中枢兴奋性的物质，包含甲基黄嘌呤类。"),
    "解离剂":("stack","可引起感知、意识与环境分离的物质。"),
    "阿片类药物":("pill","作用于阿片受体的药物，需关注呼吸抑制及依赖风险。"),
    "大麻类":("structure","包含作用于大麻素系统的物质，制剂和成分可能存在明显差异。"),
    "谵妄剂":("risk","按谵妄等中毒表现整理。此处的分类说明毒性风险，不代表治疗用途。"),
    "抗抑郁药":("heart","用于抑郁障碍等疾病的药物，换药及合用限制因成分而异。"),
    "益智剂":("neuro","按文献中的药物类别整理，名称不代表已证实能改善健康人的认知能力。"),
    "化工原料":("flask","工业化学品的理化性质、职业暴露及安全资料。"),
}
CAT_ICON.update({k:v[0] for k,v in topics.items()})
by_name={a["title"]:a for a in items}
def records(filename,size):
    path=ROOT/'articles'/filename
    if not path.exists():return
    # 一行一条，允许粘贴的批次之间有空行，避免 Markdown 解析器静默丢弃行。
    data=False
    for number,line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(),1):
        text=line.strip()
        if not text or text.startswith("#"): continue
        if not data and "|" not in text: continue
        row=[field.strip() for field in text.strip("|").split("|")]
        if row[0] in ('标题','物质一'):
            data=True
            continue
        if all(re.fullmatch(r":?-+:?",cell) for cell in row): continue
        if len(row)!=size or not all(row) or urlsplit(row[-1]).scheme!='https' or not urlsplit(row[-1]).hostname:
            raise SystemExit(f"{filename} 第 {number} 行的列数、空白项或 HTTPS 链接有误")
        data=True
        yield row
    if not data:raise SystemExit(f"{filename} 没有表格，请保留表头")
reports=[]
pairs=[]
seen=set()
for title,names,kind,note,source,url in records('_药物报告.md',6):
    names=[n.strip() for n in re.split(r'[、,，]',names)]
    if any(r["title"]==title for r in reports):raise SystemExit(f"报告标题重复 — {title}")
    if not all(t in by_name for t in names):raise SystemExit(f'{title} 的关联物质名称与文章不一致')
    reports.append(dict(title=title,names=names,kind=kind,note=note,source=source,url=url))
levels=['禁忌合用','禁止合用','应避免','严重警示','需监测']
for left,right,level,note,url in records('_合用风险.md',5):
    pair=frozenset((left,right))
    if len(pair)!=2 or pair in seen or level not in levels or not pair.issubset(by_name):
        raise SystemExit(f'请核对合用风险表的名称、风险等级或重复组合 {left}、{right}')
    seen.add(pair)
    pairs.append(dict(names=[left,right],level=level,note=note,url=url))
pairs.sort(key=lambda p:levels.index(p['level']))

def article_links(names):
    return ''.join(link(by_name[n]['url'],n,'pill') for n in names)
def report_card(r):
    return f"""<article class="report-card panel" data-type="{e(r['kind'])}">
    <div class="record-type">{icon('file')}{e(r['kind'])}<small>{e(r['source'])}</small></div>
    <h3>{e(r['title'])}</h3><p>{e(r['note'])}</p>
    <div class="record-foot"><div>{article_links(r['names'])}</div>{link(r['url'],'原文 ↗','original')}</div></article>"""
def reports_page():
    kinds=list(dict.fromkeys(r['kind'] for r in reports))
    return hero('药物报告','公开安全通报与药代研究摘要。选择物质查看对应条目，点击原文核对出处。')+f"""
    <div class="record-query"><input id="report-search" type="search" placeholder="搜索药物、标题或出处" aria-label="搜索报告">
    <select id="report-type" aria-label="报告类型"><option value="">全部类型</option>{''.join('<option>'+e(k)+'</option>' for k in kinds)}</select>
    <span id="report-count" role="status">共 {len(reports)} 份</span></div>
    <div class="records">{''.join(map(report_card,reports))}</div><p hidden id="no-report">没有匹配的报告，请换一个关键词。</p>"""
def pair_card(p):
    names=p['names']
    severity=levels.index(p['level'])
    return f"""<article class="pair-card panel tone{min(severity,3)}" data-combo="{e(json.dumps(names,ensure_ascii=False))}" data-level="{e(p['level'])}">
    <div class="record-type">{icon('risk')}{e(p['level'])}{link(p['url'],'来源 ↗','original')}</div>
    <h3>{link(by_name[names[0]]['url'],names[0])} <span>＋</span> {link(by_name[names[1]]['url'],names[1])}</h3><p>{e(p['note'])}</p></article>"""
def pair_page():
    options=''.join(f'<option>{e(n)}</option>' for n in sorted(by_name))
    return hero('不能共用的物质','按说明书区分明确禁用、应避免与需要监测的组合。仅限已收录的资料。')+f"""
    <section class="panel check-form" id="interaction"><h2>{icon("interaction")}合用风险查询</h2>
    <div class="record-query"><select id="left" aria-label="第一种物质"><option value="">选择第一种物质</option>{options}</select>
    <span>＋</span><select id="right" aria-label="第二种物质"><option value="">选择第二种物质</option>{options}</select>
    <button id="clear-combo">重置</button></div>
    <div class="level-tabs"><button class="on" data-choice="">全部</button>{''.join(f'<button data-choice="{s}">{s}</button>' for s in levels)}</div></section>
    <div class="warning">{icon("info")}未收录不代表可以合用。请咨询医生或药师，切勿自行停药或更改处方。</div>
    <h3 id="pair-count" role="status">共 {len(pairs)} 组</h3>
    <div class="records">{''.join(map(pair_card,pairs))}</div>"""
def related(a):
    risks=[p for p in pairs if a['title'] in p['names']]
    news=[r for r in reports if a['title'] in r['names']]
    cards=''
    if risks:
        cards+='<section class="supplement"><div class="section-head"><h2>'+icon('risk')+'合用风险</h2>'+link('interactions.html','查询其他组合 ›')+'</div><div class="records">'+''.join(map(pair_card,risks))+'</div></section>'
    if news:
        cards+='<section class="supplement"><div class="section-head"><h2>'+icon("file")+'药物报告</h2>'+link('reports.html','全部报告 ›')+'</div><div class="records">'+''.join(map(report_card,news))+'</div></section>'
    return cards
def disclaimer():
    return """<footer class="legal"><h3>免责声明</h3><p>本站仅供科普与资料检索，不能替代医生诊断、处方或药师指导。制剂规格、研究曲线及分类均不构成使用建议。合用风险清单并不完整，未列出的组合也可能有危险。疑似中毒、呼吸困难或无法唤醒时，请立即联系当地急救服务。</p></footer>"""
def home_news():
    return '<section class="supplement home-news"><div class="section-head"><h2>'+icon('file')+'药物报告</h2>'+link('reports.html','全部报告 ›')+'</div><div class="records">'+''.join(map(report_card,reports[:2]))+'</div></section>'


def journal_page():
    data=json.dumps(pairs,ensure_ascii=False).replace("<",r"\u003c")
    return f"""<link rel="stylesheet" href="journal.css">
    <script type="application/json" id="journal-pairs">{data}</script>
    <script defer src="journal.js"></script>
    <div id="diary">
      <div class="jtitle"><div><h1>用药记录</h1><small>仅保存在此浏览器 · 不上传</small></div>
      <button class="jbtn" data-do="new">＋ 新增记录</button></div>
      <div id="jstatus" role="status" hidden></div>
      <div class="jtabs" aria-label="日志栏目"></div>
      <div id="jview"></div>
      <dialog id="jmodal" aria-labelledby="modal-heading"></dialog>
    </div>"""
