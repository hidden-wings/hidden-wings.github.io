"""Bilingual public guidance. Email links never include manuscript text."""
from html import escape
from catalog import CFG
def contact(s,brief=False):
    from views import link,copy
    t,tr,a=s.t,s.tr,s.a
    url=CFG['homepage']+('' if s.en else 'zh/')
    title=tr('创办人及管理员','Founder &amp; Administrator')
    email=CFG['contact']
    founder=link(url,CFG['founder']+' ↗')
    label=tr('投稿及联系邮箱','Submissions &amp; Contact')
    inbox=link('mailto:'+email+'?subject=HiddenWings%20contact',tr('写联系邮件','Email the administrator'),'act')
    stamp='<p class="meta">'+tr('创办人独立运营本站，定期查看 Gmail 并亲自处理来信。','The founder runs this archive independently and checks Gmail regularly.')+'</p>'
    if brief:
        return f'<div class="founder"><h3>{a("about/",t["about"]+" HiddenWings","act")}</h3>{stamp}<p>{title} · {founder}</p><p>{label} · {a("contact/",email)}<br>{t[s.state]}</p></div>'
    return f'<div class="founder"><h2>{title}</h2>{founder}{stamp}<h3>{label}</h3><p id="address">{email}</p><div class="line">{inbox}{copy("address",tr("复制邮箱","Copy email address"))}</div></div>'
def guidance(s):
    from views import link,section,copy
    t,tr,a=s.t,s.tr,s.a
    tpl=tr("题目：\n作者：\n摘要：\n","Title: \nAuthors: \nAbstract: \n")
    s.put(('en/' if s.en else '')+'submit/metadata.txt',tpl)
    scope=tr('收录跨学科的阴性结果、复现未达标和方法失败的研究。首批仅限低风险材料，暂不接收涉及人体、实验动物、临床个案、敏感或重要数据、保密资料或危险操作的稿件。','The archive covers null results, unsuccessful replications and methods that did not work. The initial scope excludes human and animal studies, clinical cases, sensitive or regulated data, confidential material and hazardous procedures.')
    state=s.state
    opened=state=='open'
    note=tr('请从自己的邮箱发送，管理员将通过原邮件线程回复。','Send from your own email account. The administrator will reply in the same thread.') if opened else tr('目前仅接受咨询、更正与权利请求。请暂勿发送稿件或附件。','For now, please use email for questions, corrections and rights requests only. Please hold manuscripts and attachments.')
    def compose(k):
        if not opened:return ''
        return link('mailto:'+CFG['contact']+'?subject=HiddenWings%20'+k,tr('用邮件提交 ','Email a ')+k,'btn fill')
    letter=tr('直接写在邮件正文，或附 UTF-8 编码的 TXT。短文不限定结构或论文格式。请注明题名、公开署名和主学科。管理员可补录缺失信息，交作者确认。','Write in the email body or attach a UTF-8 TXT file. There is no required structure. Include the title, public author names and primary field. The administrator can add missing details with your approval.')
    paper=tr('研究论文和综述均需两份文件。一份 TXT 写明题目、作者和摘要，另一份 PDF 为全文。单份 PDF 不超过 15 MB（15,000,000 字节）。超限请自行调整后重交，平台不截断或压缩正文。','For a research paper or review, attach a TXT file with the title, authors and abstract, plus the full paper as a PDF. Each PDF must be at most 15 MB (15,000,000 bytes). Please revise larger files yourself. We do not truncate or compress manuscripts.')
    approval=tr('开放收稿后，管理员定期在 Gmail 中逐件审核，核对学科、署名、权利和文件安全。各位作者确认最终版本与 CC BY 4.0 授权后，文件才可公开。','When submissions are open, the administrator reviews each one personally in Gmail, checking the field, authorship, rights and file safety. Each author must approve the final version and CC BY 4.0 license before publication.')
    title=tr('投稿指南','Submission guide')
    download=a('submit/metadata.txt',tr('下载元数据 TXT','Download metadata TXT'),'btn','download="metadata.txt"')
    brief=tr('仅通过邮件收稿。','Email is the only submission channel.')
    body=f"""<div class="line heading"><h1>{title}</h1><strong>{t[state]}</strong></div>
<p class="lead">{brief} {note}</p>
<div class="split steps"><div>
<section id="letter"><h2>{tr('Letter · 短文','Letter')}</h2><p>{letter}</p>{compose('Letter')}</section>
<section id="paper"><h2>{tr('Paper · 研究论文与综述','Paper · Research and reviews')}</h2><p>{paper}</p>
<details><summary>{tr('元数据格式','Metadata format')}</summary><pre id="metadata">{escape(tpl)}</pre>{copy('metadata',tr('复制格式','Copy format'))}</details>{download} {compose('Paper')}</section>
<section><h2>{tr('确认与公开','Approval and publication')}</h2><p>{approval}</p>{a('policies/#scope',t['scope'])} · {a('policies/#privacy',t['privacy'])} · {a('status/',t['status'])}</section>
</div><aside>{contact(s)}<hr>{a('policies/#rights',t['rights'])}</aside></div>"""
    s.page('submit/',title,body,'submit')
    title=t['about']
    intro=tr('HiddenWings 是一个跨学科开放获取研究记录库，关注阴性结果、复现未达标和方法失败。读者可以按学科、首发月份或关键词查找记录，免费阅读和下载每个公开版本。','HiddenWings is an open archive of null results, unsuccessful replications and methods that did not work. Browse by discipline or publication month, or search by keyword. Every public version is free to read and download.')
    s.page('about/',title,f"""<div class="heading"><h1>{title} HiddenWings</h1></div>
<div class="split"><div><p>{intro}</p><p>{tr('每条记录只存入一个主学科仓，也可从相关学科找到。','Each record lives in one primary repository and can also be found under related fields.')}</p>
{a('archive/',t['nav']+' →','act')}<br>{link('https://github.com/hidden-wings/hidden-wings.github.io',tr('主站代码 ↗','Site repository ↗'))} · {link('https://github.com/hidden-wings',tr('GitHub 组织 ↗','GitHub organization ↗'))}</div><aside>{contact(s)}</aside></div>""")
    correction=link('mailto:'+CFG['contact']+'?subject=HiddenWings%20correction',tr('提交更正或撤回请求','Request a correction or withdrawal'),'act')
    concern=tr('请注明记录编号、版本和需要处理的问题。涉及隐私或权属时，请先描述情况，勿附证件或敏感资料。','Include the record ID, version and your concern. For privacy or rights issues, describe the problem without attaching ID documents or sensitive information.')
    title=t['contact']
    s.page('contact/',title,f"""<div class="heading"><h1>{title}</h1></div><div class="split"><div>{contact(s)}</div><aside>
<h2>{t['report']}</h2><p>{concern}</p>{correction}<hr><strong>{t[state]}</strong><p>{note}</p>{a('submit/',t['submit']+' →','act')}</aside></div>""")
    title=t['status']
    reply=tr('请回复原邮件并附回执号。管理员会私下告知处理进度。','Reply to the original email with your receipt number for a private update.')
    stages=tr(['管理员确认收到邮件。','核对文件和资料，必要时请作者补充。','作者确认署名、最终文件和许可。','发布后，管理员回复记录链接。'],['The administrator acknowledges receipt.','Files and metadata are checked. You may be asked for more information.','Authors confirm names, final files and licensing.','After publication, the administrator sends the record link.'])
    s.page('status/',title,'<div class="line heading"><h1>'+title+'</h1><strong>'+t[state]+'</strong></div><p>'+reply+'</p><ol class="flow">'+''.join('<li>'+line+'</li>' for line in stages)+'</ol>'+a('contact/',t['contact'],'btn'))
    sections=[
        ('about',intro+' '+a('about/',tr('创办人及管理员','Founder &amp; Administrator'))),
        ('scope',scope),
        ('screening',tr('管理员检查范围、基本信息、文件安全和授权。本站不组织同行评审。涉及管理员本人或合作者的稿件需独立复核。','The administrator checks scope, metadata, file safety and permissions. There is no peer review. Work by the administrator or close collaborators requires an independent check.')),
        ('privacy',escape(CFG['founder'])+tr(' 通过 Gmail 私下处理来信、联系方式、稿件与授权，用于联络、筛选和权利核实。待审稿、私人往来和授权凭据不公开。Gmail 与 GitHub 可能在境外处理数据，GitHub Pages 会记录访问 IP。',' handles correspondence, contact details, manuscripts and permissions privately through Gmail for communication, screening and rights checks. Pending work, messages and consent records stay private. Gmail and GitHub may process data abroad. GitHub Pages logs visitor IP addresses.')+'</p><p>'+tr('结案后 30 天内清理非必要工作副本。必要授权证明按适用期限保留，每年复核。可联系管理员申请查阅、更正、删除或撤回同意。','Unneeded working copies are removed within 30 days of closure. Essential evidence of permission is retained for the applicable period and reviewed annually. Contact the administrator to request access, correction, deletion or withdrawal of consent.')+'</p><p>'+link('https://policies.google.com/privacy','Google ↗')+' · '+link('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement','GitHub ↗')),
        ('rights',tr('作者保留著作权。每版经明确授权的正文和文件按 ','Authors retain copyright. Approved text and files in each version are licensed under ')+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0 ↗')+tr(' 开放。无需登录或付费即可阅读和下载。转载、改编及商业使用须署名、链接许可并注明修改。许可不自动覆盖网站源码、商标、个人信息或第三方材料。',' and are free to read and download without an account. Reuse, adaptation and commercial use require credit, a license link and a note of changes. The license does not automatically cover site code, trademarks, personal data or third-party materials.')),
        ('corrections',tr('更正以新版本发布，保留旧版和变更说明。暂缓或撤回后，本站移除各版下载并保留状态页。已授权的副本、公开历史及站外缓存可能继续存在。','Corrections create a new version with a change note. Earlier versions remain accessible. A hold or withdrawal replaces all versions with a notice and removes site downloads. Licensed copies, repository history and external caches may remain.')),
        ('report',concern+' '+a('contact/',t['contact']+' →')),
        ('appeal',tr('如需复核，请回复原处理邮件，说明理由和新增依据。','To appeal a decision, reply to the original message with your reasons and any new evidence.'))]
    title=t['policies']
    toc='<aside class="links"><details id="toc" open><summary>'+t['collapse']+'</summary>'+''.join(link('#'+k,t[k]) for k,_ in sections)+'</details></aside>'
    body=''.join(f'<section id="{k}" tabindex="-1"><h2>{t[k]}</h2><p>{v}</p></section>' for k,v in sections)
    s.page('policies/',title,'<div class="heading"><h1>'+title+'</h1></div><div class="archive">'+toc+'<div>'+body+'</div></div>','policies')
