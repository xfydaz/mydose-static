from pathlib import Path
from html import escape
from urllib.parse import urlsplit
import sys, hashlib, json, re, tomllib, math
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
md = MarkdownIt("commonmark", {"html": False}).enable("table")
fields=dict(zip("标题 英文名 分类 标签 CAS 分子式 分子量 摘要 制剂 规格 途径 条件 来源 达峰 达峰时间 半衰期 曲线来源 贴敷时长".split(),
                "title english category tags cas formula mass summary product strength route condition label_source peak peak half curve_source patch".split()))

def key(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]
def href(s,kind):
    return kind+"-"+key(s)+".html"
def link(url,label,cls=""):
    return f'<a class="{cls}" href="{escape(url,quote=True)}">{escape(label)}</a>'
def pill(t):
    return link(href(t,"tag"),"#"+t,"pill")
def duration(s):
    match=re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:[-—–~至～]\s*(\d+(?:\.\d+)?))?\s*(小时|分钟|h|min)?",s.strip())
    if not match: raise ValueError(f"时间 {s} 格式不正确，可写 2、1–4 或 45 分钟")
    x,y,unit=match.groups()
    span=[float(k)/(60 if unit in ('分钟','min') else 1) for k in (x,y or x)]
    if not 0 < span[0] <= span[1] <= 87600: raise ValueError("请检查时间大小和顺序")
    return span
def parse(file):
    raw=file.read_text(encoding="utf-8-sig").strip()
    if raw.startswith("+++\n"):
        header,_,body=raw[4:].partition("\n+++")
        a=tomllib.loads(header)
    else:
        a={}
        lines=raw.splitlines()
        while lines:
            s=lines[0].strip()
            if s.startswith("# "): a["title"]=s[2:].strip()
            elif s:
                m=re.fullmatch(r"([^:：]+)[:：]\s*(.*)",s)
                if not m or m[1].strip() not in fields: break
                if m[2]: a[fields[m[1].strip()]]=m[2]
            lines.pop(0)
        body="\n".join(lines)
    a.setdefault('title',file.stem)
    a.setdefault('category','未分类')
    tags=a.get('tags',[])
    if isinstance(tags,str): tags=re.split('[，,、;；]',tags)
    a["tags"]=list(dict.fromkeys(t.strip().lstrip('#') for t in tags if t.strip().lstrip('#')))
    slug=file.stem if re.fullmatch(r'[a-z0-9-]+',file.stem) else key(file.stem)
    a["url"]="entry-"+slug+".html"
    for ext in (".png",".jpg",".webp",".svg"):
        image=ROOT/"assets"/(file.stem+ext)
        if image.is_file():
            a['image']=image.name
            break
    for k in ('label_source','curve_source'):
        if k in a:
            url=urlsplit(a[k])
            if url.scheme not in ('https','http') or not url.hostname: raise ValueError("来源请填写完整网址")
    for k in ('peak','half','patch'):
        if k in a: a[k+'Range']=duration(a[k])
    if ('half' in a or 'peak' in a) and not a.get("label_source"):
        raise ValueError("达峰与半衰期需要在来源一栏填写说明书网址")
    tokens=md.parse(body)
    chunks=[]
    start=0
    label='正文'
    for i,t in enumerate(tokens):
        if t.type=="heading_open" and t.tag=="h2" and t.level==0:
            if i>start: chunks.append((label,tokens[start:i]))
            label=tokens[i+1].content.strip()
            start=i+3
    if start<len(tokens): chunks.append((label,tokens[start:]))
    a['sections']=[]
    for label,ts in chunks:
        if label in ('浓度数据','药物曲线','曲线数据'):
            if not a.get('curve_source',a.get('label_source')): raise ValueError("浓度数据需要填写曲线来源网址")
            cells=[t.content.strip() for t in ts if t.type=='inline']
            if len(cells)<6 or len(cells)%2 or sum(t.type=='th_open' for t in ts)!=2 or ts[0].type!='table_open':
                raise ValueError("浓度数据请使用两列表格，至少两行数字")
            u=re.search(r'[(（]([^()（）]+)[)）]',cells[1])
            if not u: raise ValueError('浓度列请标注单位，例如 血清浓度（mg/L）')
            factor=60 if '分钟' in cells[0] or 'min' in cells[0] else 1
            points=[]
            for x,y in zip(cells[2::2],cells[3::2]):
                x,y=float(x)/factor,float(y)
                if not (0<=x<=87600 and y>=0 and math.isfinite(y)) or points and points[-1][0]>=x:
                    raise ValueError("时间须递增，时间和浓度均不能为负")
                points.append([x,y])
            if max(y for x,y in points)==0: raise ValueError('请核对浓度，所有值均为零')
            a.update(points=points,unit=u[1])
        a["sections"].append((label,md.renderer.render(ts,md.options,{})))
    a['body']=body
    if 'summary' not in a:
        a['summary']=next((t.content[:100] for i,t in enumerate(tokens) if t.type=="inline" and tokens[i-1].type=="paragraph_open"),a['title'])
    return a

items=[]
for file in sorted((ROOT/'articles').glob('*.md')):
    if file.name.startswith('_'): continue
    try: items.append(parse(file))
    except Exception as err: raise SystemExit(f"{file.name} — {err}") from err
for field in ('url','title','cas'):
    seen_fields={}
    for a in items:
        val=a.get(field,'').strip().casefold()
        if not val or val in ('—','未知','待核实'): continue
        if val in seen_fields:raise SystemExit(f"{field} 重复 — {seen_fields[val]} 和 {a['title']}，请核对后再生成")
        seen_fields[val]=a["title"]
exec(compile((ROOT/"layout.py").read_text(encoding="utf8"), "layout.py", "exec"))
exec(compile((ROOT/"modules.py").read_text(encoding="utf8"), "modules.py", "exec"))
cats=list(topics)+sorted({a['category'] for a in items} - topics.keys() - {'仅物质库','未分类'})
tags=sorted({t for a in items for t in a["tags"]})
pages={}
def page(path,title,content,mode="other"):
    pages[path]=shell(path,title,content,mode)
page("index.html","首页",homepage()+home_news(),"home")
page("categories.html","分类",hero("物质分类","选择分类查看物质，或通过下方标签跨分类浏览。")+
     '<div class="tiles">'+mobile_categories()+'</div><h2>全部标签</h2>'+''.join(map(pill,tags)))
page("favorites.html","收藏夹",hero("我的收藏","仅保存在当前浏览器中")+'<div id="favorites"></div>')
page("reports.html","药物报告",reports_page(),"reports")
page("interactions.html","不能共用的物质",pair_page(),"interactions")
page("tools.html","工具",tools_page())
page("journal.html","用药记录",journal_page(),"journal")
page("about.html","关于",about_page())
page("library.html","物质库",listing("物质库",items),"catalogue")
for c in cats: page(href(c,"category"),c,listing(c,[a for a in items if a["category"]==c]),"catalogue")
for t in tags: page(href(t,"tag"),"#"+t,listing("#"+t,[a for a in items if t in a["tags"]]),"catalogue")
for a in items: page(a["url"],a["title"],detail(a),"article")
if '--check' in sys.argv:
    print(f"校验完成，未改动 site。{len(items)} 篇文章，{len(cats)} 个分类，{len(pairs)} 个组合，{len(reports)} 份报告")
    raise SystemExit(0)
SITE.mkdir(exist_ok=True)
for path,html in pages.items(): (SITE/path).write_text(html,encoding="utf8")
data=[{k:v for k,v in a.items() if k not in ('sections','body')} for a in items]
(SITE/"index-data.js").write_text("window.entries="+json.dumps(data,ensure_ascii=False),encoding="utf8")
for f in (ROOT/"assets").iterdir():
    if f.is_file() and f.name!='redesign.css': (SITE/f.name).write_bytes(f.read_bytes())
manifest=ROOT/'.generated.json'
if manifest.exists():
    for name in json.loads(manifest.read_text(encoding='utf8')):
        if re.fullmatch(r'(category|tag|entry)-[a-z0-9-]+\.html',name) and name not in pages:
            (SITE/name).unlink(missing_ok=True)
manifest.write_text(json.dumps(list(pages)),encoding="utf8")
print(f"{len(items)} 篇文章，{len(cats)} 个分类，{len(tags)} 个标签，{len(pages)} 个页面")
