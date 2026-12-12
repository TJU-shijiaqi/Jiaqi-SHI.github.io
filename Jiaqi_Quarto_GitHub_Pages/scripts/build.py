"""Generate two Quarto projects and CVs from public YAML. No backend."""
from pathlib import Path
import argparse, os, re, shutil, subprocess, sys, html
import yaml
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'_work'; OUT=ROOT/'_site'
FILES=['profile','education','publications','news','projects','honors','competitions','conferences','services','activities','skills','resources']
D={k:yaml.safe_load((ROOT/'data'/f'{k}.yml').read_text(encoding='utf-8')) for k in FILES}
P=D['profile']
LABELS={'zh':{'index':'主页','publications':'学术成果','projects':'科研项目','experience':'个人履历','cv':'个人简历','education':'教育经历','news':'近期动态','featured':'代表性学术成果','honors':'荣誉与奖学金','competitions':'学科竞赛','conferences':'学术交流','services':'学术服务','activities':'其他经历','skills':'专业技能','resources':'学术资源','journal':'期刊论文','conference':'会议论文','preprint':'预印本','patent':'知识产权','report':'学术报告','edit':'编辑内容','switch':'English','accepted':'已录用','published':'已发表','pdf':'PDF 简历','docx':'Word 简历','none':'相关记录将在核实后更新。'},'en':{'index':'Home','publications':'Publications','projects':'Projects','experience':'Experience','cv':'CV','education':'Education','news':'Recent News','featured':'Selected Publications','honors':'Honors & Scholarships','competitions':'Competitions','conferences':'Academic Activities','services':'Academic Service','activities':'Other Experience','skills':'Technical Skills','resources':'Research Resources','journal':'Journal Articles','conference':'Conference Papers','preprint':'Preprints','patent':'Intellectual Property','report':'Presentations','edit':'Edit content','switch':'中文','accepted':'Accepted','published':'Published','pdf':'PDF CV','docx':'Word CV','none':'Records will be added as they become available.'}}
NAV=['index','publications','projects','experience','cv']
EXPERIENCE=['education','honors','competitions','conferences','services','activities','skills']
PUB_TYPES=['journal','conference','preprint','patent','report']

def loc(x,l):
    if isinstance(x,dict): return x.get(l) or x.get('en') or x.get('zh') or ''
    return x or ''
def md(x): return str(x or '').replace('\\','\\\\').replace('*','\\*').replace('[','\\[').replace(']','\\]')
def label(l,k): return LABELS[l][k]
def sorted_rows(k): return sorted(D[k],key=lambda r:str(r.get('date') or r.get('start') or r.get('year') or ''),reverse=True)
def dates(r,l):
    start=str(r.get('start') or r.get('date') or '')
    end=str(r.get('end') or '')
    return ' – '.join(x for x in (start,end) if x)
def validate():
    if not isinstance(P,dict): raise ValueError('profile must be a mapping')
    for key in FILES[1:]:
        if not isinstance(D[key],list) or not all(isinstance(r,dict) for r in D[key]): raise ValueError(key+' must be a YAML list of mappings')
    ids=set()
    for r in D['publications']:
        for k in ('id','type','year','title','authors','venue','status'):
            if not r.get(k): raise ValueError('Missing publication field: '+k)
        if r['id'] in ids: raise ValueError('Duplicate publication ID: '+r['id'])
        ids.add(r['id'])
        if r['type'] not in PUB_TYPES or r['status'] not in ('published','accepted','preprint'): raise ValueError('Only public, verified results allowed; check type/status: '+r['id'])
        if not re.fullmatch(r'\d{4}',str(r['year'])): raise ValueError('Invalid year: '+r['id'])
        for l in ('zh','en'):
            a=loc(r['authors'],l)
            if not isinstance(a,list) or not all(isinstance(v,str) and v.strip() for v in a): raise ValueError('Authors must be lists')
            i=r.get('self_index',-1)
            if not isinstance(i,int) or not -1<=i<len(a): raise ValueError('Invalid self_index')
        if r.get('doi') and not re.fullmatch(r'10\.\d{4,9}/\S+',r['doi']): raise ValueError('Invalid DOI: '+r['doi'])
    for r in D['news']:
        if r.get('publication') and r['publication'] not in ids: raise ValueError('Unknown news publication')
    if P.get('photo'):
        photo=Path(P['photo'])
        if photo.is_absolute() or '..' in photo.parts or not (ROOT/'assets'/photo).is_file(): raise ValueError('Photo must exist under assets/')
    for k in FILES[1:]:
        for r in D[k]:
            if r.get('visibility','public')!='public': raise ValueError('Private records must never enter this repository')
            if not loc(r.get('title'),'zh') or not loc(r.get('title'),'en'): raise ValueError('Missing title in '+k)

def links(l):
    vals=[]
    if P.get('email'): vals.append('[Email](mailto:'+P['email']+')')
    for k,t in [('github','GitHub'),('scholar','Google Scholar'),('orcid','ORCID'),('researchgate','ResearchGate')]:
        if P.get(k): vals.append(f'[{t}]({P[k]})')
    vals.append(f'[{label(l,"cv")}](cv.html)')
    return ' · '.join(vals)
def pub_parts(r,l):
    a=loc(r['authors'],l); title=loc(r['title'],l); venue=loc(r['venue'],l)
    tail=', '.join(str(x) for x in (r.get('year'),r.get('volume'),r.get('pages')) if x)
    state='' if r['status']=='published' else ' ('+LABELS[l].get(r['status'],r['status'])+')'
    lang=' (in Chinese)' if l=='en' and r.get('language')=='zh' else ''
    return a,title,venue,tail+state+lang

def publication(r,l):
    a,title,venue,tail=pub_parts(r,l)
    authors=', '.join('**'+md(s)+'**' if i==r.get('self_index') else md(s) for i,s in enumerate(a))
    txt=f'{authors}{"" if authors.endswith(".") else "."} {md(title)}. **{md(venue)}**, {md(tail)}.'
    ll=[]
    if r.get('doi'): ll.append('[DOI](https://doi.org/'+r['doi']+')')
    for k,t in [('pdf','PDF'),('code','Code'),('data','Data')]:
        if r.get(k): ll.append(f'[{t}]({r[k]})')
    if ll: txt+=' '+ ' · '.join(ll)
    return txt

def entry(r,l):
    date=dates(r,l); detail=loc(r.get('detail'),l); title=md(loc(r['title'],l))
    prefix=f'**{md(date)}**　' if date else ''
    if r.get('publication'):
        paper=next(x for x in D['publications'] if x['id']==r['publication'])
        if paper.get('doi'): title=f'[{title}](https://doi.org/{paper["doi"]})'
    else: title='**'+title+'**'
    return prefix+title+(' — '+md(detail) if detail else '')
def news_rows(l):
    rows=list(D['news']); linked={r.get('publication') for r in rows}
    for r in D['publications']:
        if r['id'] in linked or r['status'] not in ('published','accepted') or r.get('news',True) is False:continue
        date=str(r.get('publication_date') or r['year'])
        status=label(l,r['status']); title=loc(r['title'],l); venue=loc(r['venue'],l)
        text=((f'论文“{title}”发表于 {venue}。' if r['status']=='published' else f'论文“{title}”被 {venue} 接收。') if l=='zh' else f'{status}: {title}, {venue}.')
        rows.append({'date':date,'title':{l:text},'publication':r['id']})
    return sorted(rows,key=lambda x:str(x.get('date','')),reverse=True)
def section(k,l,rows=None):
    rows=sorted_rows(k) if rows is None else rows
    if not rows:return ''
    return '\n\n## '+label(l,k)+'\n\n'+'\n'.join('- '+entry(r,l) for r in rows)+'\n'
def pubs(l,featured=False):
    rows=sorted_rows('publications')
    if featured: rows=[r for r in rows if r.get('featured')][:5]
    out=[]
    if featured:
        return ('\n\n## '+label(l,'featured')+'\n\n::: {.publications}\n\n'+'\n\n'.join('- '+publication(r,l) for r in rows)+'\n\n:::\n\n['+label(l,'publications')+' →](publications.html)\n') if rows else ''
    for t in PUB_TYPES:
        rr=[r for r in rows if r['type']==t]
        if not rr:continue
        out.append('## '+label(l,t)+'\n')
        for y in sorted({str(r['year']) for r in rr},reverse=True):
            out.append('### '+y+'\n\n::: {.publications}\n\n'+'\n\n'.join(f'{i}. '+publication(r,l) for i,r in enumerate([r for r in rr if str(r['year'])==y],1))+'\n\n:::\n')
    return '\n\n'.join(out)
def edit_links(l,k):
    repo=os.environ.get('GITHUB_REPOSITORY') or P.get('repository','')
    if not repo:return ''
    if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo): raise ValueError('repository should be owner/repo')
    keys={'index':['profile','news','education','publications','honors'],'publications':['publications'],'projects':['projects','resources'],'experience':EXPERIENCE,'cv':['profile','education','publications','projects','honors','competitions','conferences','services','activities','skills']}[k]
    branch=os.environ.get('GITHUB_REF_NAME','main')
    names={'profile':'个人简介' if l=='zh' else 'Profile'}
    return '\n\n::: {.page-tools}\n'+label(l,'edit')+': '+ ' · '.join(f'[{names.get(x,LABELS[l].get(x,x))}](https://github.com/{repo}/edit/{branch}/data/{x}.yml)' for x in keys)+'\n\n:::\n'
def page(k,l):
    other='en' if l=='zh' else 'zh'
    if k=='index':
        body='::: {.profile-intro}\n\n'
        if P.get('photo'): body+='::: {.profile-photo}\n\n!['+md(loc(P['name'],l))+'](assets/'+P['photo']+')\n\n:::\n\n'
        body+='::: {.profile-position}\n'+md(loc(P['position'],l))+'\n:::\n\n::: {.profile-links}\n'+links(l)+'\n:::\n\n'+loc(P['bio'],l)+'\n\n:::\n'
        body+=section('news',l,news_rows(l)[:6])+section('education',l)+pubs(l,True)+section('honors',l,[r for r in sorted_rows('honors') if r.get('featured')][:6])+section('services',l,[r for r in sorted_rows('services') if r.get('featured')][:5])
    elif k=='publications': body=pubs(l)
    elif k=='projects': body='\n'.join(section(x,l) for x in ['projects','resources']).strip() or label(l,'none')
    elif k=='experience': body='\n'.join(section(x,l) for x in EXPERIENCE)
    else:
        body=f'[{label(l,"pdf")}](../files/CV_{l}.pdf) · [{label(l,"docx")}](../files/CV_{l}.docx)\n\n'+section('education',l)+pubs(l)+''.join(section(x,l) for x in ['projects']+EXPERIENCE[1:])
    switch=f'\n\n[ {label(l,"switch")} ](../{other}/{k}.html)\n'
    return '---\n'+yaml.safe_dump({'title':loc(P['name'],l) if k=='index' else label(l,k),'toc':k!='index'},allow_unicode=True,sort_keys=False)+'---\n\n'+body+edit_links(l,k)+switch

def prepare():
    if WORK.exists():shutil.rmtree(WORK)
    WORK.mkdir()
    for l in ('zh','en'):
        base=WORK/l; base.mkdir(); shutil.copytree(ROOT/'assets',base/'assets',ignore=shutil.ignore_patterns('README.md'))
        other='en' if l=='zh' else 'zh'
        cfg={'project':{'type':'website','output-dir':'_site','render':[x+'.qmd' for x in NAV],'resources':['assets/']},'lang':'zh-CN' if l=='zh' else 'en','website':{'title':loc(P['name'],l),'search':True,'navbar':{'background':'light','left':[{'text':label(l,k),'href':k+'.qmd'} for k in NAV],'right':[{'text':label(l,'switch'),'href':'../'+other+'/index.html'}]},'page-footer':{'left':'© '+loc(P['name'],l),'right':'Built with [Quarto](https://quarto.org/)'}},'format':{'html':{'theme':'cosmo','css':'assets/style.css','toc':True,'toc-location':'right','smooth-scroll':True,'page-layout':'article'}}}
        (base/'_quarto.yml').write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
        for k in NAV:(base/(k+'.qmd')).write_text(page(k,l),encoding='utf-8')

def cv(l,dest):
    d=Document(); sec=d.sections[0]; sec.top_margin=Cm(1.9);sec.bottom_margin=Cm(1.9);sec.left_margin=Cm(2.1);sec.right_margin=Cm(2.1)
    font='Noto Sans CJK SC' if l=='zh' else 'Liberation Sans'
    for style_name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
        s=d.styles[style_name]; s.font.name=font;s.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),font);s.font.color.rgb=RGBColor.from_string('243746' if style_name!='Normal' else '25282B')
    n=d.styles['Normal'];n.font.size=Pt(10.5);n.paragraph_format.space_after=Pt(5);n.paragraph_format.line_spacing=1.14
    t=d.styles['Title'];t.font.size=Pt(24);t.font.bold=True;t.paragraph_format.space_after=Pt(3)
    h=d.styles['Heading 1'];h.font.size=Pt(13);h.font.bold=True;h.paragraph_format.space_before=Pt(12);h.paragraph_format.space_after=Pt(5)
    d.add_paragraph(loc(P['name'],l),'Title');d.add_paragraph(loc(P['position'],l));
    if P.get('email'):d.add_paragraph(P['email'])
    def cv_section(k):
        rows=sorted_rows(k)
        if not rows:return
        d.add_heading(label(l,k),1)
        for r in rows:
            p=d.add_paragraph(); date=dates(r,l)
            if date:p.add_run(date+'  ').bold=True
            p.add_run(loc(r['title'],l)).bold=True
            if loc(r.get('detail'),l):p.add_run(' — '+loc(r['detail'],l))
    cv_section('education')
    d.add_heading('研究简介' if l=='zh' else 'Research Profile',1);d.add_paragraph(loc(P['bio'],l))
    for typ in PUB_TYPES:
        rr=[r for r in sorted_rows('publications') if r['type']==typ]
        if not rr:continue
        d.add_heading(label(l,typ),1)
        for i,r in enumerate(rr,1):
            a,title,venue,tail=pub_parts(r,l);p=d.add_paragraph();p.add_run(f'{i}. ')
            for j,name in enumerate(a):
                if j:p.add_run(', ')
                p.add_run(name).bold=j==r.get('self_index')
            p.add_run(('' if a[-1].endswith('.') else '.')+' '+title+'. ');p.add_run(venue).bold=True;p.add_run(', '+tail+'.')
            if r.get('doi'):p.add_run('\nhttps://doi.org/'+r['doi'])
    for k in ['projects']+EXPERIENCE[1:]+['resources']:cv_section(k)
    dest.mkdir(parents=True,exist_ok=True);path=dest/f'CV_{l}.docx';d.save(path)
    return path

def convert_cv(dest):
    lo=shutil.which('libreoffice') or shutil.which('soffice')
    if not lo:raise RuntimeError('Install LibreOffice for automatic PDF export')
    for l in ('zh','en'):
        p=cv(l,dest); subprocess.run([lo,'-env:UserInstallation='+ (WORK/'lo-profile').resolve().as_uri(),'--headless','--convert-to','pdf','--outdir',str(dest),str(p)],check=True)
        if not p.with_suffix('.pdf').is_file():raise RuntimeError('PDF conversion failed')
def build():
    validate();prepare()
    if not shutil.which('quarto'):raise RuntimeError('Quarto CLI is required; generated source available in _work/')
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir();convert_cv(OUT/'files');shutil.copytree(OUT/'files',WORK/'files')
    for l in ('zh','en'):
        subprocess.run(['quarto','render'],cwd=WORK/l,check=True)
        shutil.copytree(WORK/l/'_site',OUT/l)
        for k in NAV:
            if not (OUT/l/(k+'.html')).is_file():raise RuntimeError('Missing output '+l+'/'+k)
    (OUT/'index.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=zh/"><title>'+html.escape(loc(P['name'],'zh'))+'</title><a href="zh/">中文</a> · <a href="en/">English</a></html>',encoding='utf-8')
    (OUT/'.nojekyll').touch()
    print('Built:',OUT)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');parser.add_argument('--test-cv',action='store_true');args=parser.parse_args()
    if args.prepare_only or args.test_cv:
        validate();prepare()
        if args.test_cv:convert_cv(WORK/'cv-test')
        print('Data validated; Quarto sources prepared in',WORK)
    else:build()
