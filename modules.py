"""从 Markdown 文章与组合表生成报告和合用风险。由 build.py 在布局加载后执行。"""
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
    "激素类":("hormone","收录人体激素及其合成类似物，涵盖性激素、甲状腺激素、糖皮质激素和肽类激素等。"),
    "化工原料":("flask","收录化工原料及暂未归类的条目。「待细分」仅为站内归档标记，不表示该物质属于工业化学品。"),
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
        yield number,row
    if not data:raise SystemExit(f"{filename} 没有表格，请保留表头")
from datetime import date

def drafts(folder):
    for file in sorted((ROOT/'articles'/folder).glob('*.md')):
        if not file.name.startswith('_'):
            yield file

def fields_from(file, allowed, required, report=False):
    lines=article_text(file).splitlines()
    data={}
    where=file.relative_to(ROOT)
    for i,line in enumerate(lines):
        text=line.strip()
        if not text: continue
        if report and text.startswith("# ") and not data:
            data["标题"]=text[2:].strip()
            continue
        m=re.fullmatch(r"([^:：]+)[:：]\s*(.*)",text)
        if not m or m[1].strip() not in allowed:
            if report and text.startswith("## "): break
            raise SystemExit(f"{where} 第 {i+1} 行无法识别，请核对字段名"+("，报告正文请从 ## 小标题开始" if report else ""))
        k=m[1].strip()
        if k in data:raise SystemExit(f"{where} 第 {i+1} 行重复填写 {k}")
        data[k]=m[2].strip()
    else:i=len(lines)
    missing=[k for k in required if not data.get(k)]
    if missing:raise SystemExit(f"{where} 缺少必填内容：{'、'.join(missing)}")
    if data.get("来源"):
        u=urlsplit(data["来源"])
        if u.scheme!='https' or not u.hostname or re.search(r'\s',data["来源"]):
            raise SystemExit(f"{where} 来源请填写完整的 HTTPS 地址")
    return data,"\n".join(lines[i:])

def read_report(file):
    meta,body=fields_from(file,"关联物质 类型 摘要 作者 日期 出处 来源 原分类 原文标签 许可".split(),"标题 类型 摘要".split(),True)
    title=meta['标题']
    names=list(dict.fromkeys(n.strip() for n in (meta.get('关联物质','').split('、') if meta.get('出处')=='站内归档' else re.split(r'[、,，]',meta.get('关联物质',''))) if n.strip()))
    if (not names and meta.get("出处")!="站内归档") or any(n not in by_name for n in names):
        raise SystemExit(f"{file.name} 关联物质请照抄物质文章标题，找不到 {','.join(n for n in names if n not in by_name)}")
    when=meta.get("日期","")
    if when:
        try:
            if date.fromisoformat(when).isoformat()!=when:raise ValueError()
        except ValueError:raise SystemExit(f"{file.name} 日期请按 YYYY-MM-DD 填写")
    if not meta.get("来源") and meta.get("出处") not in ("本站原创","站内归档"):
        raise SystemExit(f"{file.name} 请提供来源网址。自己的原创文章可将出处填为「本站原创」")
    tokens=md.parse(body)
    local_references(tokens)
    headings=[]
    for i,t in enumerate(tokens):
        if t.type=='heading_open' and t.level==0:
            if t.tag=='h1':raise SystemExit(f"{file.name} 正文请从 ## 二级标题开始")
            if t.tag=='h2':
                headings.append(tokens[i+1].content)
                t.attrSet("id","part-"+str(len(headings)))
    if not headings or not any(t.type in ("paragraph_open","table_open","fence","code_block") for t in tokens):
        raise SystemExit(f"{file.name} 请填写 ## 小标题 和正文")
    slug=file.stem if re.fullmatch(r'[a-z0-9-]+',file.stem) else key(file.stem)
    return dict(tags=meta.get("原文标签",""),license=meta.get("许可",""),category=meta.get("原分类",""),title=title,names=names,kind=meta['类型'],note=meta['摘要'],
        author=meta.get('作者',''),date=when,source=meta.get('出处') or urlsplit(meta['来源']).hostname,
        url=meta.get('来源',''),page='report-'+slug+'.html',headings=headings,
        content=md.renderer.render(tokens,md.options,{}),text=' '.join(t.content for t in tokens if t.type=='inline'))

reports=[]
for file in drafts('reports'):
    r=read_report(file)
    if any(r["title"]==other["title"] or r["page"]==other["page"] for other in reports):
        raise SystemExit(f"{file.name} 报告标题或地址重复 — {r['title']}")
    reports.append(r)
reports.sort(key=lambda r:r['date'],reverse=True)
old_table=ROOT/'articles'/'_药物报告.md'
if old_table.exists() and any(line.lstrip().startswith('|') for line in article_text(old_table).splitlines()):
    raise SystemExit("报告已经改为本地文章，请将 _药物报告.md 内的新行改写到 articles/reports/ 下。")

pairs=[]
seen={}
levels=['禁忌合用','禁止合用','应避免','严重警示','需监测']
def add_pair(where,left,right,level,note,url):
    pair=frozenset((left,right))
    if left==right:raise SystemExit(f"{where} 两种物质不能相同")
    if not pair.issubset(by_name):raise SystemExit(f"{where} 物质标题不存在：{'、'.join(pair-by_name.keys())}")
    if pair in seen:raise SystemExit(f"{where} 和 {seen[pair]} 重复组合：{left}、{right}，正反只写一次")
    if level not in levels:raise SystemExit(f"{where} 等级只能是 {'、'.join(levels)}")
    seen[pair]=where
    pairs.append(dict(names=[left,right],level=level,note=note,url=url))
for number,row in records('_合用风险.md',5):
    add_pair(f"_合用风险.md 第 {number} 行",*row)
risk_fields="物质一 物质二 等级 风险说明 来源".split()
for file in drafts('risks'):
    meta,_=fields_from(file,risk_fields,risk_fields)
    add_pair(file.name,*(meta[k] for k in risk_fields))
pairs.sort(key=lambda p:levels.index(p['level']))

def article_links(names):
    return ''.join(link(by_name[n]['url'],n,'pill') for n in names)
def report_card(r,search=False):
    return f"""<article class="report-card panel" data-type="{e(r['kind'])}" data-text="{e(r['source']+' '+r['author']+' '+r['tags']+' '+r['category']+' '+(r['text'] if search else ''))}">
    <div class="record-type">{icon('file')}{e(r['kind'])}<small>{e(r['date'] or r['source'])}</small></div>
    <h3>{link(r['page'],r['title'])}</h3><p>{e(r['note'])}</p>
    <div class="record-foot"><div>{article_links(r['names'])}</div>{link(r['page'],'阅读全文 ›','original')}</div></article>"""
def report_detail(r):
    toc=''.join(link('#part-'+str(i),name) for i,name in enumerate(r['headings'],1))
    source=link(r['url'],'查看出处') if r['url'] else ''
    meta='　·　'.join(dict.fromkeys(e(v) for v in [r['author'],r['date'],r['source'],r['license']] if v))
    more=sorted((x for x in reports if x!=r),key=lambda x:not bool(set(r['names'])&set(x['names'])))[:2]
    extra='<section class="supplement"><h2>继续阅读</h2><div class="records">'+''.join(map(report_card,more))+'</div></section>' if more else ''
    return f"""<div class="crumb">{link('index.html','首页')} › {link('reports.html','药物报告')} › {e(r['kind'])}</div>
    <article class="panel paper"><header>{icon("file")} <b>{e(r['kind'])}</b><h1>{e(r['title'])}</h1>
    <small>{meta}</small><div class="archive-meta">{e('原分类 · '+r['category'] if r['category'] else '')}　{e('  '.join('#'+x for x in r['tags'].split('、') if x))}</div><div>{article_links(r['names'])}</div></header>
    <p class="paper-lead">{e(r['note'])}</p>
    <nav aria-label="文章目录"><b>本文目录</b>{toc}</nav>
    <div class="prose">{r['content']}</div>
    <footer><span>资料出处　{e(r['source'])}</span>{source}{link('reports.html','返回报告列表 ›')}</footer></article>{extra}"""
def reports_page():
    kinds=list(dict.fromkeys(r['kind'] for r in reports))
    return hero('药物报告',f'共 {len(reports)} 篇站内文章，个人经历未经临床核实，不能作为用药依据。')+f"""
    <div class="record-query"><input id="report-search" type="search" placeholder="搜索物质、标题、正文或出处" aria-label="搜索报告">
    <select id="report-type" aria-label="报告类型"><option value="">全部类型</option>{''.join('<option>'+e(k)+'</option>' for k in kinds)}</select>
    <span id="report-count" role="status">共 {len(reports)} 篇</span></div>
    <div class="records">{''.join(report_card(r,True) for r in reports)}</div><nav id="report-pager" aria-label="报告翻页"></nav><p hidden id="no-report">没有匹配的报告，请换一个关键词。</p>"""
def pair_card(p):
    names=p['names']
    severity=levels.index(p['level'])
    return f"""<article class="pair-card panel tone{min(severity,3)}" data-combo="{e(json.dumps(names,ensure_ascii=False))}" data-level="{e(p['level'])}">
    <div class="record-type">{icon('risk')}{e(p['level'])}{link(p['url'],'查看出处','original')}</div>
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
