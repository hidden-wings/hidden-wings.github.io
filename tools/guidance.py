from html import escape
def guidance(s):
    from views import link,section,copy
    t,tr,a=s.t,s.tr,s.a
    scope=tr('收录阴性或零结果、复现未达标与方法失败。请说明比较对象与不确定性、复现目标与差异，或失效步骤与排查。仅限低风险纯文本短报告，可附一份不超过 64 KiB 的纯文本附录，均粘贴在正文。请勿发送附件、人体或动物研究、临床个案、敏感或重要数据、保密材料、可能造成现实伤害的操作、证件、个人原始资料或密钥。','We welcome null results, unsuccessful replications and methodological failures. Describe the comparison and uncertainty, the replication target and differences, or the failed step and diagnostics. Use low-risk plain text, with at most one text supplement up to 64 KiB in the message. Exclude attachments, human or animal research, clinical cases, sensitive or critical data, confidential material, harmful procedures, ID documents, personal records and keys.')
    tpl=tr("""仅供审核，不公开
使用发件地址联系。请说明全部作者是否知情同意、单位和第三方权利、限制与利益冲突。不要把联系方式写入拟公开部分。请勿发送附件或敏感资料。

拟公开内容
1. 题名、原文语言、公开署名及顺序、主学科、可选次学科、2–6 个关键词。
2. 结果类型、研究问题、原先预期、评价标准及确定时点。
3. 条件、材料或数据来源、方法、对照、样本或尝试次数。不适用时说明理由。
4. 观察、效应与不确定性、偏离计划、可能解释、不能得出的结论。
5. 阴性结果说明比较对象和测量精度。复现说明原出处、版本、方式、成功标准和差异。方法失败说明失效步骤与排查过程。
6. 数据和代码可用性、利益冲突、伦理说明、参考出处、可选纯文本附录。

审核确认
我同意按已告知范围处理此次来稿以便审核。公开文字、署名、许可及相关个人信息处理另行确认。
""","""Private screening notes
Use the sender address for contact. Confirm all authors know and agree. Note institutional and third-party rights, restrictions and conflicts. Keep contact details out of the public text. No attachments or sensitive data.

Proposed public text
1. Title, original language, public names in order, primary and optional secondary fields, 2–6 keywords.
2. Result type, question, expectation, criterion and when it was set.
3. Conditions, materials or data sources, method, controls, sample or attempts. Explain omissions.
4. Observations, effect and uncertainty, deviations, possible explanations and limitations.
5. For null results give the comparison and precision. For replications provide the source, version, approach, success criterion and differences. For method failures describe the failed step and diagnostics.
6. Data and code availability, conflicts, ethics, references and optional plain-text supplement.

Permission to screen
I agree to the described processing for screening. Publication, attribution, licensing and related data use require separate confirmation.
""")
    s.put(('en/' if s.en else '')+'submit/template.txt',tpl)
    state=s.state
    notes=dict(closed=tr('可先阅读收录范围、下载模板。请等待本站公布投稿方式。','Review the criteria and prepare a draft while submissions are closed.'),paused=tr('暂停接收新稿。已投稿作者请回复原邮件。','We are not accepting new reports. For an existing submission, reply to the original email.'),open=tr('仅限演示。请将纯文本短报告粘贴到邮件正文，勿发附件和敏感个人信息。','Preview only. Paste a plain-text report into your email. Do not send attachments or sensitive personal information.'))
    send=''
    if state=='open':
        email='submit@example.invalid'
        send=f'<p id="address">{email}</p>'+link('mailto:'+email+'?subject=HiddenWings%20submission',tr('打开邮箱','Open email app'),'btn fill')+copy('address',tr('复制地址','Copy address'))
    title=tr('投稿研究记录','Submit a research record')
    intro=tr('请将短报告写在邮件正文，不附文件或个人敏感信息。','Send a short report in the body of an email. Please leave out attachments and personal data.')
    if state!='open':intro=t[state]+' · '+notes[state]
    body=f"""<div class="line heading"><h1>{title}</h1>{s.demo}</div><p class="lead">{intro}</p>
<div class="split steps"><div>
<section><h2>{tr('核对范围','Check the scope')}</h2><p>{scope}</p>{a('policies/#scope',tr('收录标准与隐私','Check eligibility and privacy')+' →','act')}</section>
<section><h2>{tr('准备纯文本短报告','Prepare a plain-text report')}</h2><p>{tr('分开填写私下说明和拟公开文字。','Separate private notes from the text proposed for publication.')}</p>
{copy('template',tr('复制模板','Copy template'))} {a('submit/template.txt',tr('下载模板 TXT','Download template (TXT)'),'btn','download')}
<details><summary>{tr('查看完整模板','Read the full template')}</summary><pre id="template">{escape(tpl)}</pre></details></section>
<section><h2>{tr('在邮箱中自行发送','Send it from your email app')}</h2><p>{tr('开放后请核对收件人，再自行发送。收到人工回执后才算收件。普通邮件可能误投、转发或留存。','Once open, check the recipient and send the message in your email app. A personal reply confirms receipt. Email may be misdirected, forwarded or retained.')}</p>{send}</section></div>
<aside><h2>{t[state]}</h2><p>{notes[state]}</p><hr><h2>{tr('公开前','Before publication')}</h2><p>{tr('逐位作者核对最终文字、署名与许可。筛选不含同行评审。','We ask each author to confirm the final text, credit and license. Screening does not include peer review.')}</p>{a('status/',t['status']+' →','act')}</aside></div>"""
    s.page('submit/',title,body,'submit')
    status=tr('请回复原邮件，私下保留回执号。','Reply to the original email and keep your receipt number private.')
    steps=tr(['已收件','筛选中','需补充（补件后重新筛选）／未收录（可私下申请复核）／待作者确认','待发布','已公开'],['Received','Screening','More information needed (return to screening), not included (private appeal available), or awaiting author confirmation','Queued for publication','Published'])
    s.page('status/',t['status'],f'<h1>{t["status"]}</h1>{s.demo}<h2>{status}</h2><p>{t[state]} · {notes[state]}</p><ol class="flow">'+''.join('<li>'+x+'</li>' for x in steps)+'</ol><p>'+tr('公开前可撤回。回执号只用于定位，不能单独证明身份。此处不显示个人进度。','You may withdraw before publication. Receipt numbers locate a message and do not prove identity. Private status is never shown here.')+'</p>'+a('policies/#report',t['report']),'submit')
    policies=dict(
      about=tr('HiddenWings 是 Augustus Ji 发起的独立、非营利、跨学科研究记录项目。运营责任人与联系渠道待确认。仅展示虚构样例。编号仅供站内引用，无 DOI 或长期保存承诺。','HiddenWings is an independent, nonprofit, interdisciplinary archive initiated by Augustus Ji. Operator and contact channel to be confirmed. Fictional examples only. IDs are local references. No DOI or permanent preservation is promised.'),
      screening=t['review']+tr('管理员检查材料完整性、局限、公开授权和明显风险。平台未独立核实结论。可依证据申请更正。未达到目标不等于效应为零，也不能证明原研究错误。',' Screening checks completeness, limitations, permission to publish and apparent risks. The findings have not been independently verified. Corrections may be requested with evidence. Missing a target does not establish a zero effect or invalidate an earlier study.'),
      scope=scope,
      privacy=tr('暂未收稿。处理者、邮箱服务商、接收地区、留存期限和权利联系渠道待确认。拟用发件地址、往来、稿件和授权证据处理筛选与权利核对。审核同意仅限已告知用途，署名、公开及相关境外处理须分别确认。可独立请求查阅、更正、删除个人信息或撤回同意。站点不添加跟踪，GitHub 可能记录访问 IP 并在美国等地处理数据。','Intake is closed. Controller, mail provider, destination regions, retention periods and rights contact remain to be confirmed. Sender details, correspondence, reports and permission records would support screening and rights checks. Permission to screen covers the stated purpose only. Attribution, publication and relevant international processing require separate confirmation. You may independently request access, correction or deletion of personal data, or withdraw consent. We add no tracking. GitHub may log IP addresses and process data in the US or elsewhere.'),
      rights=tr('作者保留版权。逐人确认最终文字、署名、版本、附录与许可。指定正文及附录适用 CC BY 4.0，可商业再利用和改编，须署名、链接许可并标明修改。软件、个人信息和第三方材料不随之授权。推入公开仓即可能被复制、分叉、归档或按托管条款用于 AI 训练。','Authors retain copyright. Each author must confirm the final text, attribution, version, supplement and license. CC BY 4.0 permits commercial reuse and adaptation of designated reports and supplements with credit, a license link and a note of changes. This excludes software, personal data and third-party material. Public commits may be copied, forked, archived or used for AI training under hosting terms.'),
      corrections=tr('请在原线程核实身份和授权。争议核实期间可暂缓所有版本。更正生成新版本并说明修订，撤回后仅保留安全通知。无法保证追回下载、分叉和缓存。撤回不自动撤销已合规取得的许可。','Verify identity and permission in the original thread. All versions may be hidden during review. Corrections create a new version with a change note. Only a safe notice remains after withdrawal. Prior downloads, forks and caches may remain. Withdrawal does not automatically cancel valid licenses.'),
      appeal=tr('私人联系方式待确认。已有来信请直接回复原线程，提供公开编号、问题类型、必要说明和私下联系方式。冒用、隐私和侵权先核查权利风险，误导或方法纠错核对证据，申诉请附补充依据。请勿公开指控或披露个人资料。','Private contact to be confirmed. Reply to the original thread with the public ID, issue type, essential details and private contact. Impersonation, privacy and infringement receive rights review. Misleading claims and methodological corrections receive evidence review. Include new evidence for an appeal. Avoid public accusations and personal details.'))
    if not s.demo:
        policies['about']=policies['about'].replace('仅展示虚构样例。','示例与真实目录相互独立。').replace('Fictional examples only.','Fictional examples are separate from the live archive.')
    links=''.join(link('#'+k,t[k]) for k in policies)
    body=f"""<h1>{t['policies']}</h1><p>V0.1 · {tr('演示稿，生效日期待确认','Demo, effective date to be confirmed')}</p>
<div class="archive"><aside class="links"><details open id="toc"><summary>{t['collapse']}</summary>{links}</details></aside><div>"""
    for k,v in policies.items():
        body+=('<span id="report"></span>' if k=='appeal' else '')+f'<h2 tabindex="-1" id="{k}">{t[k]}</h2><p>{v}</p>'
        if k=='rights':body+=link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0 ↗')+' · '+link('https://docs.github.com/en/site-policy/github-terms/github-terms-of-service','GitHub ↗')
    s.page('policies/',t['policies'],body+'</div></div>','policies')
