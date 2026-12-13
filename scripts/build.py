"""Build a bilingual Quarto academic website from public YAML files."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse, os, re, shutil, subprocess, html
from urllib.parse import urlsplit
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORK, OUT = ROOT/'_work', ROOT/'_site'
NAV = ['index','experience','publications','honors']
FILES = ['profile','research','publication_categories','publications','projects','honors','competitions','education','experience','services','news']
D = {k: yaml.safe_load((ROOT/'data'/f'{k}.yml').read_text(encoding='utf-8')) for k in FILES}
P = D['profile']
REPO = os.environ.get('GITHUB_REPOSITORY') or P['repository']
L = {'zh': ['主页','个人经历','学术成果','荣誉奖励'], 'en': ['Home','Experience','Publications','Honors & Awards']}
LABEL = {l: dict(zip(NAV,v)) for l,v in L.items()}
LABEL['zh'].update(profile='个人资料',publication_categories='论文研究方向分类',projects='科研项目',education='教育经历',services='学术服务与兼职',news='近期动态',competitions='学科竞赛',journal='期刊论文',conference='会议论文',preprint='预印本',patent='发明专利',software='软件著作权',resource='开源数据',accepted='已录用',published='已发表',released='已公开',awarded='已授权',applied='已申请',title='荣誉称号',scholarship='奖学金',work='科研与工作经历',direction='研究方向',vertical='纵向科研项目',engineering='重大工程关键技术研究项目',industry='企业产学研合作项目',international='国际合作研究项目',student='学生科研与创新项目',national='国家级',provincial='省部级',university='校级竞赛',other='其他竞赛')
LABEL['en'].update(profile='Profile',publication_categories='Publication categories',projects='Research Projects',education='Education',services='Academic Services & Appointments',news='Recent News',competitions='Academic Competitions',journal='Journal Articles',conference='Conference Papers',preprint='Preprints',patent='Patents',software='Software Copyrights',resource='Open Research Data',accepted='Accepted',published='Published',released='Released',awarded='Granted',applied='Filed',title='Honors & Distinctions',scholarship='Scholarships',work='Research & Professional Experience',direction='Research Interests',vertical='Funded Research Projects',engineering='Major Engineering Projects',industry='Industry–University Collaboration',international='International Research Collaboration',student='Student Research & Innovation Projects',national='National Competitions',provincial='Provincial Competitions',university='University Competitions',other='Other Competitions')
PUB_TYPES=['journal','conference','preprint','patent','software','resource']
PROJ_TYPES=['vertical','engineering','industry','international','student']

def loc(v,l):
    return (v.get(l) or v.get('en') or v.get('zh') or '') if isinstance(v,dict) else (v if v is not None else '')
def md(v):
    return str(v or '').replace('\\','\\\\').replace('*','\\*').replace('[','\\[').replace(']','\\]').replace('<','&lt;').replace('>','&gt;')
def lab(l,k): return LABEL[l][k]
def b(v): return '**'+md(v)+'**'
def url(v): return str(v).replace(' ','%20').replace('(','%28').replace(')','%29').replace('<','%3C').replace('>','%3E')
def link(label,target): return f'[{md(label)}](<{url(target)}>)'
def date(r,l):
    start=str(r.get('start') or r.get('date') or r.get('year') or '')
    end=str(r.get('end') or '')
    if end.lower() in ('present','至今'): end='至今' if l=='zh' else 'Present'
    return ' – '.join(v for v in (start,end) if v)
def rows(k): return sorted(D[k],key=lambda r:str(r.get('date') or r.get('start') or r.get('year') or ''),reverse=True)
def doi(r):
    v=str(r.get('doi') or '').strip()
    return re.sub(r'^https?://(?:dx\.)?doi\.org/','',v,flags=re.I)
def check_url(v,local=False):
    if not v:return
    if local and not urlsplit(str(v)).scheme:
        p=Path(v)
        if p.is_absolute() or '..' in p.parts or not str(v).startswith(('assets/','papers/')) or not (ROOT/p).is_file():raise ValueError(f'Invalid local link: {v}; use assets/ or papers/')
    elif urlsplit(str(v)).scheme not in ('http','https') or not urlsplit(str(v)).netloc:raise ValueError(f'Expected http(s) link: {v}')
def validate():
    if not re.fullmatch(r'[\w.-]+/[\w.-]+',REPO): raise ValueError('Invalid repository')
    for k in FILES[1:]:
        if not isinstance(D[k],list) or not all(isinstance(r,dict) for r in D[k]):raise ValueError(f'{k}.yml must be a list')
        for r in D[k]:
            if r.get('visibility','public')!='public': raise ValueError('Private records must stay outside this public repository')
            if not loc(r.get('title'),'zh'): raise ValueError(f'Missing title in {k}')
    ids=[r.get('id') for r in D['publication_categories']]
    if not all(isinstance(i,str) and i for i in ids) or len(ids)!=len(set(ids)):raise ValueError('Publication category IDs must be unique and nonempty')
    seen=set()
    for r in D['publications']:
        i=r.get('id'); typ=r.get('type')
        if not i or i in seen:raise ValueError(f'Missing/duplicate publication id: {i}')
        seen.add(i)
        if typ not in PUB_TYPES:raise ValueError(f'Invalid publication type: {i}')
        if (r.get('status')!='under_review' or r.get('year')) and not re.fullmatch(r'\d{4}',str(r.get('year',''))):raise ValueError(f'Invalid publication year: {i}')
        if typ=='journal' and r.get('category') not in ids:raise ValueError(f'Unknown category in {i}; add it to publication_categories.yml')
        if typ in ('journal','conference','preprint'):
            if r.get('status') not in ('published','accepted','preprint') and not (typ=='journal' and r.get('status')=='under_review') and not (typ=='conference' and r.get('status')=='conference_record'):raise ValueError(f'Invalid public paper status: {i}')
            for l in L:
                a=loc(r.get('authors'),l)
                if not isinstance(a,list) or not a or not all(isinstance(s,str) and s.strip() for s in a):raise ValueError(f'Invalid authors: {i}')
                j=r.get('self_index',-1)
                if not isinstance(j,int) or not -1<=j<len(a):raise ValueError(f'Invalid self_index: {i}')
            if not loc(r.get('venue'),'zh'):raise ValueError(f'Missing venue: {i}')
        if doi(r) and not re.fullmatch(r'10\.\d{4,9}/\S+',doi(r)):raise ValueError(f'Invalid DOI: {i}')
        for key in ('pdf','code','data','url'): check_url(r.get(key),True)
        check_url(r.get('pdf_access_url'))
    for r in D['experience']:
        links=r.get('detail_links',[])
        if not isinstance(links,list):raise ValueError('experience detail_links must be a list')
        for item in links:
            if not isinstance(item,dict) or not item.get('url'):raise ValueError('Missing experience detail link URL')
            check_url(item['url'])
            for l in L:
                label=loc(item.get('label'),l)
                if not label or label not in loc(r.get('detail'),l):raise ValueError(f'Experience link label not found: {label}')
    for r in D['news']:
        if r.get('publication') and r['publication'] not in seen:raise ValueError('Unknown news publication')
    for k,allowed in [('honors',['title','scholarship']),('competitions',['national','provincial','university','other'])]:
        for r in D[k]:
            if r.get('type' if k!='competitions' else 'level') not in allowed:raise ValueError(f'Invalid category in {k}: {r}')
    for k in ('github','scholar','orcid','researchgate','institution_url'):check_url(P.get(k))
    if P.get('photo'):
        check_url(P['photo'],True)
        if not str(P['photo']).startswith('assets/'):raise ValueError('Photo must be in assets/')

def profiles(l,home=False):
    result=[]
    if home:
        label='电子邮箱' if l=='zh' else 'Email'
        address=str(P.get('email') or '').strip()
        result.append(md(label)+('：' if l=='zh' else ': ')+(link(address,'mailto:'+address) if address else ''))
    for k,t in [('scholar','谷歌学术' if l=='zh' else 'Google Scholar'),('orcid','ORCID'),('researchgate','ResearchGate')]:
        result.append(link(t,P[k]) if P.get(k) else md(t))
    return result

def publication(r,l):
    title=loc(r['title'],l); venue=loc(r.get('venue'),l); a=loc(r.get('authors'),l)
    authors=', '.join(b(s) if i==r.get('self_index') else md(s) for i,s in enumerate(a)) if isinstance(a,list) else md(a)
    prefix=authors+(' ' if authors.endswith('.') else '. ') if authors else ''
    tail=', '.join(str(v) for v in [r.get('year'),r.get('volume'),r.get('pages'),r.get('number')] if v)
    status=r.get('status'); state=' ('+lab(l,status)+')' if status in ('accepted','awarded','applied') else ''
    lang=' (in Chinese)' if l=='en' and r.get('language')=='zh' else ''
    if r['type'] in ('journal','conference'):
        if isinstance(a,list) and a:
            sep='，' if l=='zh' and r.get('language')=='zh' else ', '
            authors=sep.join(b(name) if i==r.get('self_index') else md(name) for i,name in enumerate(a))
            prefix=authors+(' ' if a[-1].endswith('.') else '. ')
        year=str(r.get('year') or '')
        volume=str(r.get('volume') or '')
        pages=str(r.get('pages') or '')
        if r['type']=='journal':
            if l=='zh' and r.get('language')=='zh':
                tail=year+('，'+volume if volume else '')+('：'+pages if pages else '')
            else:
                tail=(volume+' ('+year+')' if volume else year)+(', '+pages if pages else '')
        else:
            tail=year+(', vol. '+volume if volume else '')+(', pp. '+pages if pages else '')
        if status=='under_review':
            s=prefix+md(title)+'. '+('[***'+md(venue)+'***]{.publication-venue} ' if venue else '')+'(Under Review).'+lang
        elif status=='conference_record':
            s=prefix+md(title)+'. '+('[***'+md(venue)+'***]{.publication-venue},' if venue else '')
        else:
            s=prefix+md(title)+'. '+('[***'+md(venue)+'***]{.publication-venue}, ' if venue else '')+md(tail)+state+lang+'.'
    else:
        s=prefix+md(title)+'. '+(b(venue)+', ' if venue else '')+md(tail)+state+lang+'.'
    details=loc(r.get('detail'),l)
    if details:s+=' '+md(details)
    ll=[]
    if r['type'] in ('journal','conference','preprint'):
        def paper_button(label, target, description):
            return (f'<a class="publication-link" href="{html.escape(str(target),quote=True)}" '
                    f'target="_blank" rel="noopener noreferrer" title="{html.escape(description,quote=True)}" '
                    f'aria-label="{html.escape(description,quote=True)}">{label}</a>')
        if doi(r):ll.append(paper_button('DOI','https://doi.org/'+doi(r),'查看 DOI' if l=='zh' else 'Open DOI'))
        # Prefer explicitly configured PDF, then a real local file, then the publisher access page.
        default_pdf='papers/'+str(r['id'])+'.pdf'
        pdf=r.get('pdf') or (default_pdf if (ROOT/default_pdf).is_file() else '')
        access=r.get('pdf_access_url')
        if pdf:ll.append(paper_button('PDF',pdf,'阅读 PDF 全文' if l=='zh' else 'Read full-text PDF'))
        elif access:ll.append(paper_button('PDF',access,'前往出版社获取 PDF（可能需要订阅）' if l=='zh' else 'Access PDF via publisher (subscription may be required)'))
        for k,t in [('code','Code'),('data','Data'),('url','链接' if l=='zh' else 'Link')]:
            if r.get(k) and r[k]!=access:ll.append(paper_button(t,r[k],t))
        return s+(' <span class="publication-links">'+' '.join(ll)+'</span>' if ll else '')
    if doi(r):ll.append(link('DOI','https://doi.org/'+doi(r)))
    for k,t in [('pdf','PDF'),('code','Code'),('data','Data'),('url','链接' if l=='zh' else 'Link')]:
        if r.get(k):ll.append(link(t,r[k]))
    return s+(' '+ ' · '.join(ll) if ll else '')
def linked_detail(r,l):
    text=loc(r.get('detail'),l)
    targets={loc(item['label'],l):item['url'] for item in r.get('detail_links',[]) if loc(item.get('label'),l)}
    if not targets:return md(text)
    pattern=re.compile('|'.join(re.escape(label) for label in sorted(targets,key=len,reverse=True)))
    parts=[]; pos=0
    for match in pattern.finditer(text):
        label=match.group()
        venue=f'[*{md(label)}*](<{url(targets[label])}>)' + '{.experience-venue style="color: #28465c; font-style: italic;"}'
        parts.extend((md(text[pos:match.start()]),venue))
        pos=match.end()
    parts.append(md(text[pos:]))
    return ''.join(parts)

def entry(r,l):
    parts=[b(date(r,l))] if date(r,l) else []
    title=loc(r['title'],l); paper=next((p for p in D['publications'] if p['id']==r.get('publication')),None)
    if paper and doi(paper):parts.append(link(title,'https://doi.org/'+doi(paper)))
    else:parts.append(b(title) if not r.get('publication') else md(title))
    for k in ('agency','number','detail','role','rank','contribution'):
        v=loc(r.get(k),l)
        if v:parts.append(linked_detail(r,l) if k=='detail' and r.get('detail_links') else md(v))
    return '　'.join(parts)
def education_entry(r,l):
    return '　'.join(md(v) for v in (date(r,l),loc(r['title'],l),loc(r.get('detail'),l)) if v)

def award_entry(r,l):
    # Plain text for honors, scholarships and competitions; no automatic bold.
    return '　'.join(md(v) for v in (date(r,l),loc(r['title'],l),*(loc(r.get(k),l) for k in ('agency','number','detail','role','rank','contribution'))) if v)

def home_award_entry(r,l):
    # Home-only overrides preserve the complete records on the honors page.
    h=r.get('home') or {}
    d=h.get('date') or date(r,l)
    t=loc(h.get('title') or r['title'],l)
    agency=loc(h.get('agency') or r.get('agency'),l)
    return '　'.join(md(v) for v in (d,t,agency) if v)

def project_entry(r,l):
    # Plain text for project entries only; keep the numbered list.
    return '　'.join(md(v) for v in (date(r,l),loc(r['title'],l),*(loc(r.get(k),l) for k in ('agency','number','detail','role','rank','contribution'))) if v)

def experience_block(title, rr, l):
    # A real unordered list: one bullet per experience, optional second paragraph.
    heading='\n\n## '+md(title)+'\n\n'
    items=[]
    for r in rr:
        meta=b(loc(r['title'],l))
        if date(r,l):meta=md(date(r,l))+'　'+meta
        agency=loc(r.get('agency'),l)
        if agency:meta+=('，' if l=='zh' else ', ')+md(agency)
        meta+=('。' if l=='zh' else '.')
        item='- '+meta
        if loc(r.get('detail'),l):
            detail=linked_detail(r,l)
            item+='\n\n'+'\n'.join('    '+line if line else '' for line in detail.splitlines())
        items.append(item)
    return heading+('::: {.research-experience-list}\n\n'+'\n\n'.join(items)+'\n\n:::' if items else '&nbsp;')+'\n'

def block(title, rr, l,level=2,renderer=entry,ordered=False,anchor=None):
    heading='\n\n'+'#'*level+' '+md(title)+(f' {{#{anchor}}}' if anchor else '')+'\n\n'
    return heading+('\n\n'.join(('1. ' if ordered else '- ')+renderer(r,l) for r in rr) if rr else '&nbsp;')+'\n'
def group(title,groups,l):
    return '\n\n## '+md(title)+'\n'+(''.join(groups) or '\n&nbsp;\n')
def news(l):
    rr=list(D['news']); linked={r.get('publication') for r in rr}
    for r in D['publications']:
        if r['type'] not in ('journal','conference') or r['status'] not in ('published','accepted') or r['id'] in linked or r.get('news',True) is False:continue
        t=loc(r['title'],l);v=loc(r['venue'],l)
        text=(f'论文 “{t}” 发表于 {v}。' if r['status']=='published' else f'论文 “{t}” 被 {v} 接收。') if l=='zh' else (f'Paper “{t}” was published in {v}.' if r['status']=='published' else f'Paper “{t}” was accepted by {v}.')
        rr.append({'date':str(r.get('publication_date') or r['year']),'title':{l:text},'publication':r['id']})
    for k in ('honors','competitions'):
        for r in D[k]:
            if r.get('news') is True:rr.append(r)
    return sorted(rr,key=lambda r:str(r.get('date') or r.get('year') or ''),reverse=True)[:8]
def news_entry(r,l):
    # Keep full dates for sorting; display only the year on the home page.
    full_date=date(r,l)
    match=re.match(r'^\d{4}',full_date)
    parts=[b(match.group() if match else full_date)] if full_date else []
    text=loc(r['title'],l)
    paper=next((p for p in D['publications'] if p['id']==r.get('publication')),None)
    venue=loc(paper.get('venue'),l) if paper else ''
    target=('https://doi.org/'+doi(paper) if doi(paper) else paper.get('url')) if paper else ''
    if venue and venue in text:
        # The final occurrence is the venue in the citation, not a word in the title.
        before, _, after=text.rpartition(venue)
        styled=(f'[*{md(venue)}*](<{url(target)}>)' + '{.news-venue style="color: #28465c !important; font-style: italic !important; font-weight: normal;"}') if target else '*'+md(venue)+'*'
        parts.append(md(before)+styled+md(after))
    else:
        parts.append(md(text))
    for k in ('agency','number','detail','role','rank','contribution'):
        v=loc(r.get(k),l)
        if v:parts.append(linked_detail(r,l) if k=='detail' and r.get('detail_links') else md(v))
    return '　'.join(parts)

def home(l):
    # An HTML image deliberately avoids Pandoc/Quarto implicit figure captions.
    photo_alt = '个人免冠照' if l=='zh' else 'Profile photograph'
    photo = ('<img class="profile-photo" src="'+html.escape(url(P['photo']),quote=True)+'" alt="'+photo_alt+'" decoding="async">') if P.get('photo') else '<div class="profile-photo-placeholder" role="img" aria-label="'+photo_alt+'"></div>'
    side='\n\n'.join([photo,'::: {.profile-name}\n'+b(loc(P['name'],l))+'\n:::',md(loc(P['position'],l)),link(loc(P['institution'],l),P['institution_url']) if P.get('institution_url') else md(loc(P['institution'],l)), '\n\n'.join(profiles(l,True))])
    featured=sorted([r for k in ('honors','competitions') for r in D[k] if r.get('featured') is True],key=lambda r:(r.get('home') or {}).get('order',999))
    bio_label='个人简介' if l=='zh' else 'About'
    sections=[(lab(l,'news'),'recent-news',news(l)),(lab(l,'education'),'education',rows('education')),('荣誉与奖项' if l=='zh' else 'Honors & Awards','honors-awards',featured),('学术服务' if l=='zh' else 'Academic Service','academic-service',[r for r in rows('services') if r.get('featured',True)][:8])]
    main='## '+bio_label+' {#about}\n\n'+(loc(P['bio'],l) or '&nbsp;')+''.join(block(t,rr,l,anchor=a,renderer=education_entry if a=='education' else news_entry if a=='recent-news' else home_award_entry if a=='honors-awards' else entry) for t,a,rr in sections)
    return '::::: {.home-grid}\n\n:::: {.profile-side}\n\n'+side+'\n\n::::\n\n:::: {.home-body}\n\n'+main+'\n\n::::\n\n:::::\n'

def page(k,l):
    if k=='index':body=home(l)
    elif k=='publications':
        body=('学者主页：' if l=='zh' else 'Scholar profiles: ')+' · '.join(profiles(l))+'\n\n'
        body+=block(lab(l,'direction'),D['research'],l,renderer=lambda r, lang: md(loc(r['title'],lang)),ordered=True,anchor='research-directions')
        journals=[r for r in rows('publications') if r['type']=='journal']
        # Retain legacy papers assigned to 'other' without showing an Other heading.
        categories=[c for c in D['publication_categories'] if str(c['id']).lower()!='other' and str(loc(c['title'],'zh')).strip() not in ('其他','其他研究') and str(loc(c['title'],'en')).strip().lower() not in ('other','other research')]
        ids={c['id'] for c in categories}
        uncategorized=[r for r in journals if r['category'] not in ids]
        body+='\n\n## '+lab(l,'journal')+' {#journal-articles}\n\n'
        if uncategorized:body+='\n\n'.join('- '+publication(r,l) for r in uncategorized)+'\n'
        for c in categories:
            matching=[r for r in journals if r['category']==c['id']]
            if matching or c.get('show_empty',False):body+=block(loc(c['title'],l),matching,l,3,publication)
        if not journals:body+='&nbsp;\n'
        body+=block(lab(l,'conference'),[r for r in rows('publications') if r['type']=='conference'],l,renderer=publication,anchor='conference-papers')
        body+=block(lab(l,'projects'),rows('projects'),l,renderer=project_entry,ordered=True,anchor='research-projects')
        body+=block(lab(l,'patent'),[r for r in rows('publications') if r['type']=='patent'],l,renderer=publication,anchor='patents')
        body+=block(lab(l,'resource'),[r for r in rows('publications') if r['type']=='resource'],l,renderer=publication,anchor='open-data')
    elif k=='honors':
        body=''.join(block(lab(l,t),[r for r in rows('honors') if r['type']==t],l,renderer=award_entry) for t in ('title','scholarship'))
        body+=group(lab(l,'competitions'),[block(lab(l,t),[r for r in rows('competitions') if r['level']==t],l,3,renderer=award_entry) for t in ('national','provincial','university','other') if any(r['level']==t for r in D['competitions'])],l)
    else:body=block(lab(l,'education'),rows('education'),l,renderer=education_entry)+experience_block(lab(l,'work'),rows('experience'),l)+block(lab(l,'services'),rows('services'),l)
    meta={'title':loc(P['name'],l) if k=='index' else lab(l,k),'toc':k!='index','page-layout':'full' if k=='index' else 'article'}
    return '---\n'+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False)+'---\n\n'+body+'\n'
def branding_asset(key):
    # Optional original logos: use an explicit profile setting, or detect a standard filename.
    config=P.get('logos') or {}
    explicit=config.get(key) if isinstance(config,dict) else None
    names=[str(explicit)] if explicit else []
    stem={'tongji':'tongji-logo','aegis':'aegis-logo','favicon':'favicon'}[key]
    names+=['assets/'+stem+ext for ext in ('.svg','.png','.webp','.jpg','.jpeg','.ico')]
    for name in names:
        p=Path(name)
        if not p.is_absolute() and '..' not in p.parts and name.startswith('assets/') and p.suffix.lower() in ('.svg','.png','.webp','.jpg','.jpeg','.ico') and (ROOT/p).is_file():
            return p.as_posix()
    return ''

def branding_markup(l):
    entries=[]
    for key,alt in [('tongji','同济大学' if l=='zh' else 'Tongji University'),('aegis','AEGIS 研究组' if l=='zh' else 'AEGIS Research Group')]:
        src=branding_asset(key)
        if not src:continue
        img='<img class="academic-brand-logo academic-brand-'+key+'" src="'+html.escape(url(src),quote=True)+'" alt="'+html.escape(alt,quote=True)+'">'
        if key=='tongji' and P.get('institution_url'):
            img='<a class="academic-brand-link" href="'+html.escape(P['institution_url'],quote=True)+'" aria-label="'+html.escape(alt,quote=True)+'">'+img+'</a>'
        entries.append(img)
    return '<div class="academic-brand" role="group" aria-label="'+('机构标识' if l=='zh' else 'Institutional logos')+'">'+''.join(entries)+'</div>' if entries else ''

def prepare():
    if WORK.exists():shutil.rmtree(WORK)
    WORK.mkdir()
    updated=datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d')
    for l in L:
        base=WORK/l;base.mkdir()
        for folder in ('assets','papers'):
            if (ROOT/folder).exists():shutil.copytree(ROOT/folder,base/folder,ignore=shutil.ignore_patterns('README.md'))
        other='en' if l=='zh' else 'zh'; switch='EN' if l=='zh' else '中文'
        # Absolute path is deliberately avoided: project Pages lives below a repo subpath.
        # JS changes the language link to the corresponding page, not only the other home.
        script=f'''<script>document.addEventListener('DOMContentLoaded',function(){{const a=[...document.querySelectorAll('.navbar a')].find(x=>x.textContent.trim()==={switch!r});if(a){{const page=location.pathname.split('/').pop()||'index.html';a.setAttribute('href','../{other}/'+page);}}}});</script>'''
        # A template keeps the real logos out of the page until a navbar exists.
        # Relative paths are valid on all four pages of each language site.
        brand=branding_markup(l)
        if brand:
            script+='\n<template id="academic-brand-template">'+brand+'</template>\n'
            script+="""<script>
(function(){
  function mountAcademicBrand(){
    const navbar=document.querySelector('#quarto-header nav.navbar') || document.querySelector('nav.navbar');
    const template=document.getElementById('academic-brand-template');
    if(!navbar || !template || navbar.querySelector('.academic-brand')) return;
    const container=navbar.querySelector('.navbar-container') || navbar.querySelector('.container-fluid') || navbar;
    container.prepend(template.content.cloneNode(true));
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',mountAcademicBrand);
  else mountAcademicBrand();
})();
</script>"""
        (base/'switch.html').write_text(script,encoding='utf-8')
        cfg={'project':{'type':'website','output-dir':'_site','render':[k+'.qmd' for k in NAV],'resources':[x+'/' for x in ('assets','papers') if (base/x).exists()]},'lang':'zh-CN' if l=='zh' else 'en','website':{'title':loc(P['name'],l),'search':True,'navbar':{'title':False,'background':'light','right':[{'text':lab(l,k),'href':k+'.qmd'} for k in NAV]+[{'text':switch,'href':'../'+other+'/index.html'}]},'page-footer':{'center':('网页更新时间：' if l=='zh' else 'Last updated: ')+updated}},'format':{'html':{'theme':'cosmo','css':'assets/style.css','toc':True,'toc-depth':3,'toc-location':'right','toc-title':'该页面内容' if l=='zh' else 'On this page','smooth-scroll':True,'include-after-body':'switch.html','grid':{'body-width':'850px','margin-width':'220px'}}}}
        favicon=branding_asset('favicon')
        if favicon:cfg['website']['favicon']=favicon
        (base/'_quarto.yml').write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
        for k in NAV:(base/(k+'.qmd')).write_text(page(k,l),encoding='utf-8')
def build():
    validate();prepare()
    if not shutil.which('quarto'):raise RuntimeError('Quarto CLI required; source generated in _work/')
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    for l in L:
        subprocess.run(['quarto','render'],cwd=WORK/l,check=True)
        shutil.copytree(WORK/l/'_site',OUT/l)
        for k in NAV:
            if not (OUT/l/(k+'.html')).is_file():raise RuntimeError(f'Missing rendered page {l}/{k}')
        # Preserve bookmarks to the previous Research page.
        (OUT/l/'research.html').write_text('<!doctype html><html lang="'+('zh-CN' if l=='zh' else 'en')+'"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=publications.html#research-directions"><title>'+html.escape(lab(l,'publications'))+'</title><a href="publications.html#research-directions">'+html.escape(lab(l,'publications'))+'</a></html>',encoding='utf-8')
    (OUT/'index.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=zh/"><title>'+html.escape(loc(P['name'],'zh'))+'</title><a href="zh/">中文</a> · <a href="en/">English</a></html>',encoding='utf-8')
    (OUT/'.nojekyll').touch()
    print('Built:',OUT)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
    if a.prepare_only:validate();prepare();print('Validated; generated 8 Quarto pages in',WORK)
    else:build()
