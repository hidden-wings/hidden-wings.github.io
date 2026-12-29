from catalog import *
from html import escape as e
from calendar import month_name
from collections import defaultdict
from guidance import guidance

def chunks(rows,n=20):return [rows[i:i+n] for i in range(0,len(rows),n)] or [[]]
def short(a):
    row={k:a[k] for k in 'id version title summary subject kind language first_published secondary_subjects authors keywords method_tags'.split()}
    row['supplement']='yes' if 'supplement' in a else 'no'
    row['translations']=a.get('translations',{})
    return row
def link(href,text,cls='',extra=''):return f'<a href="{e(href)}" class="{cls}" {extra}>{text}</a>'
def section(title,body):return f'<section><h2>{title}</h2>{body}</section>'
def copy(id,label):
    return f'<button class="js" data-copy="{id}">{label}</button><small role="status"></small>'
def paged(route,n):return route+(f'page/{n}/' if n>1 else '')
def lang(a,k):return f'<span lang="{a["language"]}">{e(a[k])}</span>'

class Site:
    def __init__(self,put,base,language,rows,state,mode):
        self.put,self.base,self.language,self.rows,self.state=put,base,language,rows,state
        self.en=language=='en'
        self.root=base+('en/' if self.en else '')
        self.t=read(ROOT/'i18n'/(language+'.json'))
        self.mode=mode
        self.demo=f'<b class="demo">{self.t["demo"]}</b>' if mode=='demo' else ''
        self.months=sorted({a['first_published'][:7] for a in rows},reverse=True)
        self.fields={k:v[int(self.en)] for k,v in SUB.items()}
        self.screen=f'<span class="review" id="review">ⓘ　{self.t["review"]}</span>'
        self.empty='<section class="empty"><h2>'+self.t['empty']+'</h2><p>'+self.tr('第一条记录公开后会显示在这里。你可以先阅读收录标准或准备短报告。','The first public record will appear here. You can review the criteria or prepare a short report.')+'</p>'+self.a('policies/#scope',self.tr('了解收录标准','Read the criteria'),'btn')+' '+self.a('submit/',self.tr('查看投稿指南','Read the submission guide')+' →','act')+'</section>'
    def tr(self,z,en):return en if self.en else z
    def a(self,path,text,cls='',extra=''):return link(self.root+path,text,cls,extra)
    def dt(self,s):
        year,m,*day=map(int,s.split('-'))
        if self.en:return (str(day[0])+' '+month_name[m][:3] if day else month_name[m])+' '+str(year)
        return f'{year} 年 {m} 月'+(f' {day[0]} 日' if day else '')
    def page(self,path,title,body,active='',index=True):
        t,tr,a,B=self.t,self.tr,self.a,self.base
        other='zh' if self.en else 'en'
        alt=B+('' if self.en else 'en/')+path
        nav=''.join(a(k+'/',t[k],'','aria-current="page"' if active==k else '') for k in ('browse','archive','submit','policies'))
        footer=''.join(a('policies/#'+k,t[k]) for k in ['screening','privacy','rights','report'])+a('status/',t['status'])
        if self.mode=='public' and path=='':
            dest=self.base+'demo/'+('en/' if self.en else '')
            body=body.replace('<div id="intro"', '<div class="invitation">'+link(dest,tr('探索虚构示例 →','Explore the fictional demo →'),'act')+'<span>'+tr('真实目录尚无记录，暂未开放投稿。','The live archive is empty. Submissions are closed.')+'</span></div><div id="intro"')
        if self.mode=='demo' and B.endswith('/demo/'):
            back=B[:-5]+('en/' if self.en else '')
            footer+=link(back,tr('返回正式目录','Return to the live archive'))
        canonical=CFG['origin']+self.root+path
        robots='noindex,nofollow' if self.demo or not index else 'index,follow'
        s=f"""<!doctype html><html lang="{self.language}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'">
<title>{e(title)} · HiddenWings{' · Demo' if self.demo else ''}</title><meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="{other}" href="{CFG['origin']+alt}">
<link rel="icon" href="{B}assets/icon.svg"><link rel="stylesheet" href="{B}assets/site.css"><script src="{B}assets/app.js" defer></script></head>
<body data-base="{B}" data-root="{self.root}"><a href="#main" class="skip">{tr('跳到正文','Skip to content')}</a>
<header><a href="{self.root}" class="brand"><img src="{B}assets/mark.svg" alt="">HiddenWings</a>
<nav id="nav" aria-label="{tr('主导航','Main')}">{nav}</nav>
<div class="switch">{link(alt,tr('EN','中文'),'','id="switch" lang="'+other+'"')}<b>{tr('中文','EN')}</b></div>
<button class="js menu" data-open="{t['menu']}" data-close="{t['close']}" aria-label="{t['menu']}" aria-controls="nav" aria-expanded="false">☰</button></header>
<main id="main" tabindex="-1">{body}</main>
<footer><strong>HiddenWings</strong>　{tr('独立、非营利的国际研究记录平台','An independent, nonprofit international archive of research records')} {self.demo}
<div>{footer}</div>{tr('目录更新于','Archive updated')} {self.dt(CFG['updated'])} · UTC+8</footer></body></html>"""
        self.put(self.root[len(B):]+path+('' if path.endswith('.html') else 'index.html'),s,index and not self.demo)
    def row(self,r):
        t=self.t
        return f"""<article aria-describedby="review"><div class="line"><strong>{t[r['kind']]}　·　{self.fields[r['subject']]}</strong><time>{self.dt(r['first_published'])}</time></div>
<h3>{self.a('r/'+r['id']+'/',lang(r,'title'))}</h3><p>{lang(r,'summary')}</p><code>{r['id']}　 ·　 v{r['version']}</code></article>"""
    def search(self,home=False):
        tr,t,a=self.tr,self.t,self.a
        return f"""<div class="search js" role="search"><input id="term" spellcheck="false" data-full="{t['placeholder']}" type="search" autocomplete="off" aria-label="{t['query']}" placeholder="{t['placeholder']}"><button class="fill" id="search">{t['search']}</button></div>
<noscript>{a('browse/',t['browseAll'])} · {a('archive/',t['nav'])}</noscript>"""
    def results(self,initial):
        t,tr=self.t,self.tr
        groups={'field':self.fields,'kind':{k:t[k] for k in SPECIAL},'month':{m:self.dt(m) for m in self.months},'language':{k:t[k] for k in ['zh','en']},'supplement':{k:t[k] for k in ['any','yes','no']}}
        controls=''
        for name,opts in groups.items():
            controls+=f'<fieldset><legend>{t[name]}</legend>'
            year=''
            for k,label in opts.items():
                if name=='month' and k[:4]!=year:
                    year=k[:4]
                    controls+='<b>'+year+'</b>'
                typ='radio' if name=='supplement' else 'checkbox'
                controls+=f'<label><input type="{typ}" name="{name}" value="{k}" {"checked" if k=="any" else ""}>{label}</label>'
            controls+='</fieldset>'
        vocab=e(dump(dict(t=t,fields=SUB,total=len(self.rows))).decode())
        return f"""<div id="work" data-vocab="{vocab}" class="results">
<aside id="panel" class="js" aria-label="{t['filters']}"><div class="line"><h2>{t['filters']}</h2><button class="reset">{t['reset']}</button><button class="mobile" id="cancel" aria-label="{tr('关闭筛选','Close filters')}">×</button></div>
{controls}<div class="mobile"><button class="reset">{t['reset']}</button><button id="apply" class="fill" aria-live="polite">{t['show'].format(n=len(self.rows))}</button></div></aside>
<div><div class="line"><button id="filters" class="js mobile" aria-expanded="false" aria-controls="panel">{t['filters']} (0)</button><b id="count" role="status">{t['count'].format(n=len(self.rows))}</b><small>{tr('按首次公开日期倒序','Newest first')}</small></div>
<div id="chips"></div>{self.screen}<div id="list">{initial}</div>
<div class="js share"><button id="share">{tr('复制筛选链接','Copy filter link')}</button> <span role="status"></span> <small id="exclude"></small></div></div></div>"""
    def home(self):
        tr,t,a=self.tr,self.t,self.a
        heading=tr('哪些尝试没有达到预期？','What didn’t go as expected?')
        subjects=[k for k in SUB if any(k in [r['subject']]+r['secondary_subjects'] for r in self.rows)][:4]
        links=''.join(a('subjects/'+k+'/',self.fields[k]+' <span>→</span>') for k in subjects)
        latest=''.join(self.row(r) for r in self.rows[:3]) or self.empty
        self.page('',heading,f"""<div class="hero"><h1>{tr('哪些尝试没有<span class="break">达到预期？</span>','What didn’t go<wbr> as expected?')}</h1><p>{tr('面向全球研究者，收录阴性结果、复现未达标与方法失败的研究记录。','An international archive of null results, unsuccessful replications and methodological failures.')}</p>
{self.search(True)}<div class="note">{self.screen}{a('policies/#screening',tr('了解筛选规则','How screening works')+' →','act')}{a('archive/',t['fields']+' →','act smallfield')}</div></div>
<div id="intro" class="split"><div><div class="line top"><h2>{t['latest']}</h2>{self.demo}{a('browse/',tr('查看全部','View all')+' →','act')}</div>{latest}{a('browse/',tr('查看全部','View all')+' →','smallfield act')}<p>{t['count'].format(n=len(self.rows))} · {tr('更新于','Updated')} {self.dt(CFG['updated'])}</p></div>
<aside class="links" id="subjects"><h2>{t['fields']}</h2>{links}{a('archive/',t['all']+' <span>→</span>')}</aside></div>
<template id="dynamic">{self.results('').replace(self.screen,self.demo)}</template>""")
    def listing(self,route,title,rows,before='',browse=False):
        a,tr,t=self.a,self.tr,self.t
        pages=chunks(rows)
        for i,rs in enumerate(pages,1):
            body=''.join(self.row(r) for r in rs) or self.empty
            if len(pages)>1:
                body+='<div class="line">'+(a(paged(route,i-1),t['prev']) if i>1 else '')+t['page'].format(n=i,m=len(pages))+(a(paged(route,i+1),t['next']) if i<len(pages) else '')+'</div>'
            head=f'<div class="line heading"><h1>{title}</h1>{self.demo}</div>'
            if browse:content=self.search()+self.results(body)
            else:content=f'<div class="archive">{before}<div>{self.screen}<h2>{t["count"].format(n=len(rows))}</h2>{body}</div></div>'
            self.page(paged(route,i),title,head+content,'browse' if browse else 'archive')
    def directories(self):
        t,a,tr=self.t,self.a,self.tr
        self.listing('browse/',t['records'],self.rows,browse=True)
        bins=defaultdict(list)
        for r in self.rows:
            m=r['first_published'][:7]
            for k in [None,r['subject']]+r['secondary_subjects']:
                for month in [None,m]:bins[k,month].append(r)
        bins.setdefault((None,None),[])
        def url(k,m):return ('subjects/'+k+'/' if k else 'archive/')+(m+'/' if m else '')
        for (k,m),rows in list(bins.items()):
            def item(s,d,name):
                n=len(bins.get((s,d),[]))
                return a(url(s,d),name+'　'+str(n),'','aria-current="page"' if (s,d)==(k,m) else '') if n else ''
            title=' · '.join(x for x in [self.fields.get(k),self.dt(m) if m else ''] if x) or t['nav']
            months=item(k,None,tr('全部月份','All months'))+''.join(item(k,d,self.dt(d)) for d in self.months)
            side=item(None,m,t['all'])+''.join(item(s,m,label) for s,label in self.fields.items())
            self.listing(url(k,m),title,rows,'<aside class="links">'+a('archive/',tr('← 返回归档','← Back to archive'))+'<details open><summary>'+t['month']+'</summary>'+months+'</details><details open><summary>'+t['field']+'</summary>'+side+'</details></aside>')
    def common(self):
        self.home()
        self.directories()
        guidance(self)
        tr=self.tr
        title=tr('找不到这个页面','Page not found')
        self.page('404.html',title,'<h1>404 · '+title+'</h1>'+self.a('',tr('首页','Home'),'btn')+' '+self.a('browse/',self.t['browseAll'],'btn'),index=False)

    def detail(self,versions,v,latest=False):
        t,tr,a=self.t,self.tr,self.a
        r=versions[v]
        id=r['id']
        url='r/'+id+'/'
        fixed=url+f'v{v}/'
        orig=r['language']
        stamp=CFG['origin']+self.base+('en/' if orig=='en' else '')+fixed
        langt=read(ROOT/'i18n'/(orig+'.json'))
        authors=', '.join(r['authors'])
        citation=(('Fictional demo · ' if orig=='en' else '虚构示例 · ') if self.demo else '')+authors+' ('+r['first_published'][:4]+'). '+r['title']+(' [Research record, not peer reviewed]. ' if orig=='en' else '［研究记录，未经同行评审］. ')+f'HiddenWings, {id}, v{v}, '+r['version_date']+', '+stamp
        fields='question expectation criterion criterion_timing conditions method sample comparison replication_mode target_reference differences failed_step diagnostics uncertainty deviations explanation availability ethics_statement conflicts references keywords method_tags secondary_subjects'.split()
        def value(k,vocab):
            s=r[k]
            if k=='criterion_timing':return vocab['noTiming' if s=='none' else s]
            if k=='secondary_subjects':return ' · '.join(SUB[x][int(vocab==langt and orig=='en' or vocab!=langt and self.en)] for x in s) or '—'
            return (', '.join(s) or '—') if isinstance(s,list) else s
        filename=id+f'-v{v}.txt'
        txt=citation+'\n'+('DEMO · Fictional example · 虚构示例\n' if self.demo else '')+langt['review']+'\nCC BY 4.0 · https://creativecommons.org/licenses/by/4.0/\n'
        txt+=langt['kind']+' · '+langt[r['kind']]+'\n'+langt['subject']+' · '+SUB[r['subject']][int(orig=='en')]+'\n'
        for key in ['first_published','version_date','summary','observation','limitations']+fields+['change_note']:
            if key in r:txt+='\n'+langt[key]+'\n'+value(key,langt)+'\n'
        if 'translations' in r:txt+='\n'+langt['translations']+'\n'+r['translations']['title']+'\n'+r['translations']['summary']+'\n'
        if 'supplement' in r:txt+='\n'+langt['supplement']+'\n'+r['_source']+'\n'+r['supplement']['sha256']+'\n'
        if not latest and not self.en:self.put(fixed+'report.txt',txt)
        old=''
        if v<len(versions):
            old='<p class="warn">'+tr(f'这是历史版本 v{v}。已有更新版本。',f'You are viewing v{v}. A newer version is available. ')+a(url,t['view']+' v'+str(len(versions)))+'</p>'
        history=''
        for i,b in sorted(versions.items(),reverse=True):
            note=b.get('change_note',t['first_published'])
            history+=f'<li>{a(url+"v"+str(i)+"/","v"+str(i))} · {self.dt(b["version_date"])} '+(tr('最新版','Latest') if i==len(versions) else '')+(' · '+tr('正在浏览','Viewing') if v==i else '')+f'<br><span lang="{b["language"] if i>1 else self.language}">{e(note)}</span></li>'
        details=''.join(f'<dt>{t[k]}</dt><dd lang="{self.language if k in ("criterion_timing","secondary_subjects") else orig}">{e(value(k,t))}</dd>' for k in fields if k in r)
        if 'translations' in r:
            trans=r['translations']
            translation=f'<details><summary>{t["translations"]}</summary><div lang="{"en" if orig=="zh" else "zh"}">{e(trans["title"])}<p>{e(trans["summary"])}</p></div></details>'
        else:translation=tr('仅有'+t[orig]+'原文','Original available in '+t[orig]+' only')
        sup='<p class="meta">'+tr('此版本无附录','No supplement for this version')+'</p>'
        if 'supplement' in r:
            s=r['supplement']
            sup=f"""<h3>{tr('报告与附录','Report and supplement')}</h3><code>supplement.txt · {s['bytes']} B · CC BY 4.0</code>
<details><summary>SHA-256</summary><code>{s['sha256']}</code></details>
{link(r['_source'],tr('在 GitHub 查看并下载附录 ↗','View and download supplement on GitHub ↗'))}
<p class="meta">{tr('外部网站 · 无法打开附录？仍可阅读报告。','External site · Can’t open the supplement? The report is still available.')}</p>
<details><summary>{tr('来源地址','Source link')}</summary><code id="source">{r['_source']}</code></details>{copy('source',tr('复制来源地址','Copy source link'))}"""
        body=f"""<div class="line back">{a('browse/',tr('← 返回结果','← Back to results'),'act')}{self.demo}</div>{old}
<div class="line"><strong>{t[r['kind']]}　·　{self.fields[r['subject']]}</strong>{self.screen}</div>
<h1>{lang(r,'title')}</h1>
<div class="meta"><span lang="{orig}">{e(authors)}</span>　·　{t['first_published']} {self.dt(r['first_published'])}　·　{t['version_date']} {self.dt(r['version_date'])}　·　<code>{id}　·　v{v}</code>　·　{translation}</div>
<div class="detail"><div>{section(t['observation'],'<p>'+lang(r,'observation')+'</p>')}{section(t['limitations'],'<p>'+lang(r,'limitations')+'</p>')}</div>
<aside><h2>{tr('此版本','This version')}</h2><p class="meta">v{v}　·　{self.dt(r['version_date'])}　·　{len(txt.encode())} B</p>
{link(self.base+fixed+'report.txt',t['download'],'btn fill','download="'+filename+'"')}
{copy('citation',t['cite'])}<details><summary>{tr('引用文本','Citation text')}</summary><p id="citation" lang="{orig}">{e(citation)}</p></details>
{sup}<hr><details id="history"><summary>{t['history']}</summary><ol>{history}</ol></details>
{link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0 ↗','act')}<br>{a('policies/#report',t['report'])}</aside>
<div><h2>{tr('研究设计与披露','Design and disclosures')}</h2><dl>{details}</dl>{a('policies/#screening',t['screening'])} · {a('policies/#rights',t['rights'])}</div></div>"""
        self.page(url if latest else fixed,r['title']+f' · v{v}',body,'browse')
    def notice(self,n):
        t,tr=self.t,self.tr
        reason=t[{'review':'reviewReason','rights':'rightsReason','request':'request'}[n['reason']]]
        title=t[n['status']]
        style='warn' if n['status']=='hold' else 'error'
        for v in [0]+n['versions']:
            route='r/'+n['id']+'/'+(f'v{v}/' if v else '')
            self.page(route,title,f"""<h1 class="{style}">{title}</h1>{self.demo}<p>{n['id']} · {self.dt(n['date'])} · {reason}</p><p>{tr('站外已有副本可能仍存在。','Copies elsewhere may remain available.')}</p>{self.a('policies/#report',t['report'])}""",index=False)
