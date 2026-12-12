"""Optional: fetch a Crossref record as a YAML draft; never writes files or publishes."""
import argparse,json,re,urllib.parse,urllib.request,yaml
p=argparse.ArgumentParser();p.add_argument('doi');args=p.parse_args()
doi=re.sub(r'^https?://(?:dx\.)?doi\.org/','',args.doi.strip(),flags=re.I)
if not re.fullmatch(r'10\.\d{4,9}/\S+',doi):p.error('Invalid DOI')
req=urllib.request.Request('https://api.crossref.org/works/'+urllib.parse.quote(doi,safe=''),headers={'User-Agent':'AcademicProfileDOI/1.0 (manual lookup)'})
with urllib.request.urlopen(req,timeout=25) as f:r=json.load(f)['message']
title=r.get('title',[''])[0];venue=r.get('container-title',[''])[0];authors=[', '.join(x for x in (a.get('family',''),a.get('given','')) if x) for a in r.get('author',[])];year=(r.get('published',{}).get('date-parts',[[None]])[0][0]);vol=str(r.get('volume',''));issue=r.get('issue');vol+=f'({issue})' if issue else ''
record={'id':'replace-with-unique-id','type':'conference' if r.get('type')=='proceedings-article' else 'journal','year':year,'title':{'zh':title,'en':title},'authors':{'zh':authors,'en':authors},'self_index':-1,'venue':{'zh':venue,'en':venue},'volume':vol,'pages':r.get('article-number') or r.get('page',''),'doi':doi,'status':'published','featured':False,'language':r.get('language','en'),'pdf':'','code':'','data':''}
print('# 草稿：核对作者、本人序号（从0开始）、题名、年份及发表状态后再复制到 publications.yml。')
print(yaml.safe_dump([record],allow_unicode=True,sort_keys=False))
