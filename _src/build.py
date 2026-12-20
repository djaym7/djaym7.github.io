"""Rebuild the static paper pages and exports. Run with Python 3.9+."""
import json
import re
from grants import grant_page
from html import escape as esc
from pathlib import Path
from urllib.parse import urljoin

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = 'https://djaym7.com/'
papers = json.loads((SRC / 'papers.json').read_text())
patents = json.loads((SRC / 'patents.json').read_text())
home = (ROOT / 'index.html').read_text()
person = {'@type': 'Person', '@id': SITE+'#jay-desai', 'name': 'Jay Desai', 'url': SITE,
          'image': SITE+'dp.jpeg', 'jobTitle': 'Senior Applied Scientist',
          'worksFor': {'@type': 'Organization', 'name': 'Amazon'},
          'sameAs': ['https://scholar.google.com/citations?user=4e4eGucAAAAJ',
                     'https://github.com/djaym7', 'https://linkedin.com/in/djaym7']}
def write(path, text):
    file = ROOT / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(re.sub(r" +$", "", text, flags=re.M), encoding='utf-8')

def link(href, label):
    return f'<a href="{esc(href)}">{esc(label)}</a>'

def jsonld(obj):
    raw = json.dumps({'@context':'https://schema.org', **obj}, ensure_ascii=False, indent=2)
    return '<script type="application/ld+json">\n'+raw.replace('<', r'\u003C')+'\n</script>'

def bibtex(p):
    kind = 'inproceedings' if 'book' in p else 'misc'
    fields = {'title': '{'+p['title']+'}', 'author': ' and '.join(p['authors']), 'year': p['date'][:4]}
    if 'book' in p:
        fields['booktitle'] = '{'+p['book']+'}'
    elif 'arxiv' in p:
        fields.update(eprint=p['arxiv'], archivePrefix='arXiv')
    if 'publisher' in p:
        fields.update(publisher=p['publisher'], pages=p['pages'].replace('-', '--'))
    if 'doi' in p:
        fields['doi'] = p['doi']
    fields['url'] = p['source']
    rows = ',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())
    return '@'+kind+'{'+p['slug']+',\n'+rows+'\n}\n'

def csl(p):
    people = [a.rsplit(' ', 1) for a in p['authors']]
    d = {'id':p['slug'], 'type':'paper-conference' if 'book' in p else 'article',
         'title':p['title'], 'author':[{'given':g,'family':f} for g,f in people],
         'issued':{'date-parts':[[int(part) for part in p['date'].split('-')]]},
         'URL':p['source'], 'keyword':p['topics']}
    for src,dst in [('book','container-title'),('doi','DOI'),('pages','page'),('publisher','publisher')]:
        if src in p:
            d[dst] = p[src]
    if 'arxiv' in p and 'book' not in p:
        d.update(archive='arXiv', archive_location=p['arxiv'])
    return d

def paper_meta(p, url, pdf):
    fields = [('title', p['title']), *[('author',a) for a in p['authors']],
              ('publication_date', p['date'].replace('-','/')), ('abstract_html_url',url),
              ('language','en')]
    if 'book' in p:
        fields.append(('conference_title',p['book']))
    if 'pages' in p:
        first,last=p['pages'].split('-')
        fields.extend([('firstpage',first),('lastpage',last)])
    if 'doi' in p:
        fields.append(('doi',p['doi']))
    if 'arxiv' in p:
        fields.append(('arxiv_id',p['arxiv']))
    tags = [f'<meta name="citation_{k}" content="{esc(v)}">' for k,v in fields]
    authors = [person if name=='Jay Desai' else {'@type':'Person','name':name} for name in p['authors']]
    article = {'@type':'ScholarlyArticle','@id':url+'#paper','url':url,
               'mainEntityOfPage':url, 'name':p['title'], 'headline':p['title'],
               'author':authors, 'datePublished':p['date'], 'inLanguage':'en',
               'description':p['description'], 'keywords':p['topics'].split(', '),
               'sameAs':[p['source']]}
    if 'doi' in p:
        article['sameAs'] = list(dict.fromkeys([p['source'],'https://doi.org/'+p['doi']]))
        article['identifier'] = {'@type':'PropertyValue', 'propertyID':'DOI','value':p['doi']}
    if 'book' in p:
        article['isPartOf']={'@type':'CreativeWork','name':p['book']}
    if pdf:
        article['encoding']={'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':pdf}
        tags.append(f'<link rel="alternate" type="application/pdf" href="{esc(pdf)}">')
    if 'version' in p:
        article['dateModified']=p['version']
    return '\n    '.join(tags+[jsonld(article)])

def section(text, name, value):
    start='<!-- '+name+':start -->'
    end='<!-- '+name+':end -->'
    a,b=text.index(start)+len(start),text.index(end)
    return text[:a]+'\n'+value+text[b:]

nav = re.search(r'<nav class="top-nav">.*?</nav>',home,re.S)[0]
nav = nav.replace('href="#top"','href="/"').replace('href="#','href="/#')
theme = re.search(r'<script>.*?</script>',home,re.S)[0]
works = {p['slug']:('/'+kind+'/'+p['slug']+'/', p['title'])
         for kind,records in [('papers',papers),('patents',patents)] for p in records}

def related(p):
    links = ''.join(f'<li>{link(*works[key])}</li>' for key in p.get('related',[]))
    if not links:
        return ''
    return f'<section id="related"><h2>Related work</h2><ul>{links}</ul></section>'

items, rows, references, urls = [], [], [], [SITE]
md=['# Jay Desai', '', '> Papers, preprints and patents by Jay Desai and collaborators. The newest paper is first.',
    '', '## Papers', '']
for index,p in enumerate(papers):
    folder = 'papers/'+p['slug']+'/'
    path = '/'+folder
    url = urljoin(SITE,path)
    assert url not in urls
    urls.append(url)
    title, authors = esc(p['title']), esc(', '.join(p['authors']))
    venue, year = esc(p['venue']), p['date'][:4]
    source = p['source']
    pdf = None
    if source.endswith('.pdf'):
        pdf = source
        primary = link(source,'Workshop PDF')
    elif 'aclanthology.org' in source:
        primary = link(source,'ACL Anthology')
        pdf = source.rstrip('/')+'.pdf'
    elif 'arxiv.org' in source:
        primary = link(source,'arXiv:'+p['arxiv'])
        pdf = source.replace('/abs/', '/pdf/')
    else:
        primary = link(source,'IEEE Xplore')
    links = [primary]
    if pdf and source!=pdf:
        links.append(link(pdf,'Full paper (PDF)'))
    if source.endswith('.pdf') and 'arxiv' in p:
        links.append(link('https://arxiv.org/abs/'+p['arxiv'],'arXiv:'+p['arxiv']))
    links.append(link('#cite','Cite this paper'))
    doi = ''
    if 'doi' in p:
        doi = '<p class="identifier">DOI '+link('https://doi.org/'+p['doi'],p['doi'])+'</p>'
    label = 'Latest paper' if index==0 else 'Paper'
    study = (SRC/'study.html').read_text() if p['slug']=='dont-over-engineer-it' else ''
    if 'detail' in p:
        d = p['detail']
        target = pdf+'#page='+str(d['page']) if d['page'] else source
        study = f"""<section id="results">
                <h2>{esc(d['heading'])}</h2>
                <p>{esc(d['text'])}</p>
                <p class="source-note">See {link(target,d['reference'])} for details.</p>
            </section>"""
    description = esc(p['description'])
    date = p['date']
    date_text = 'First posted '+date+' · Revised '+p['version'] if 'version' in p else date
    bib = bibtex(p)
    references.append(bib)
    write(folder+'citation.bib',bib)
    write(folder+'citation.json',json.dumps([csl(p)],indent=2,ensure_ascii=False)+'\n')
    write(folder+'index.html',f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title} · Jay Desai</title>
    <meta name="description" content="{description}">
    <link rel="canonical" href="{url}">
    <link rel="alternate" type="application/x-bibtex" href="{url}citation.bib">
    <meta property="og:type" content="article">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{description}">
    <meta property="og:url" content="{url}">
    <meta name="twitter:card" content="summary">
    {paper_meta(p,url,pdf)}
    <link rel="stylesheet" href="/style.css">
</head>
<body id="top">
    <a class="skip-link" href="#paper">Skip to paper</a>
    {nav}
    <main class="paper-page">
        <article id="paper">
            <header>
                <p class="paper-date">{label} · {date_text}</p>
                <h1>{title}</h1>
                <p class="citation_author">{authors}</p>
                <p class="venue">{venue}</p>
            </header>
            <nav class="paper-links" aria-label="Read and cite">{' '.join(links)}</nav>
            <section id="summary">
                <h2>Research summary</h2>
                <p>{esc(p['summary'])}</p>
            </section>
            {study}
            <section id="cite">
                <h2>Cite this paper</h2>
                {doi}
                <pre><code>{esc(bib.strip())}</code></pre>
                <div class="paper-links">
                    <a href="citation.bib" download="{p['slug']}.bib">Download BibTeX</a>
                    <a href="citation.json" download="{p['slug']}.json">Download CSL JSON</a>
                </div>
            </section>
            {related(p)}
        </article>
        <footer><a href="/#publications">← All papers by Jay Desai</a></footer>
    </main>
    {theme}
</body>
</html>
''')
    items.append({'@type':'ListItem','position':index+1,'name':p['title'],'url':url})
    md.append(f"- [{p['title']}]({url}) ({year}). {p['description']} [Source]({source})")
    byline=authors.replace('Jay Desai','<strong>Jay Desai</strong>')
    latest = '<span class="latest">Latest</span>' if index==0 else ''
    finding = ''
    if p['slug']=='dont-over-engineer-it':
        finding = '<p class="finding">Across 14 models on SWE-bench Verified, a short prompt reduced the mean Over-Engineering Score by 40% on average. The overall change in issue resolution was not statistically significant.</p>'
    rows.append(f'''                    <li class="pub-item">
                        <div><time datetime="{year}">{year}</time>{latest}</div>
                        <div>
                            <a href="{path}" class="pub-title">{title}</a>
                            <p class="pub-authors">{byline}</p>
                            <p class="pub-venue">{venue}</p>
                            {finding}
                            <p class="pub-resources">{primary} · {link(path+'#cite','BibTeX')}</p>
                        </div>
                    </li>'''.replace('                            \n',''))
patent_rows, patent_items, patent_records = [], [], []
md.extend(['','## Patents',''])
for p in patents:
    path,title = works[p['slug']]
    url = urljoin(SITE,path)
    assert url not in urls
    urls.append(url)
    patent_items.append({'@type':'ListItem','position':len(patent_items)+1,'name':title,'url':url})
    html,bib,record = grant_page(p,url,person,nav,theme,related(p),jsonld)
    folder = path.lstrip('/')
    write(folder+'index.html',html)
    write(folder+'citation.bib',bib)
    write(folder+'citation.json',json.dumps([record],indent=2,ensure_ascii=False)+'\n')
    references.append(bib)
    patent_records.append(record)
    md.append(f"- [{title}]({url}) · {p['display']} · {p['date']}. {p['description']} [Source]({p['source']})")
    byline=esc(', '.join(p['authors'])).replace('Jay Manishbhai Desai','<strong>Jay Manishbhai Desai</strong>')
    patent_rows.append(f"""                <div class="pub-item">
                    <time datetime="{p['date']}">{p['date'][:4]}</time>
                    <div>
                        <a href="{path}" class="pub-title">{esc(title)}</a>
                        <p class="pub-authors">{byline}</p>
                        <p class="pub-venue">{esc(p['display'])} · Granted {p['date']} · {esc(p['assignee'])}</p>
                        <p class="finding">The system estimates where an object touches the floor and checks whether the footprint overlaps a restricted zone.</p>
                        <p class="pub-resources">{link(p['source'],'Google Patents')} · {link(path+'#cite','BibTeX')}</p>
                    </div>
                </div>""")
home=section(home,'patents','\n'.join(patent_rows)+'\n                ')
profile={'@graph':[{'@type':'ProfilePage','url':SITE,'mainEntity':person,
                    'mentions':[{'@id':SITE+'#publications'},{'@id':SITE+'#patents'}]},
                   {'@type':'ItemList','@id':SITE+'#publications','name':'Papers by Jay Desai',
                    'numberOfItems':len(items),'itemListElement':items},
                   {'@type':'ItemList','@id':SITE+'#patents','name':'Patents by Jay Desai',
                    'numberOfItems':len(patent_items),'itemListElement':patent_items}]}
home=section(home,'research','    '+jsonld(profile)+'\n    ')
home=section(home,'papers','                <ul class="pub-list">\n'+'\n'.join(rows)+'''
                </ul>
                <p class="export-list">Papers and patents · <a href="/publications.bib" download>BibTeX</a> · <a href="/publications.json" download>CSL JSON</a></p>
                ''')
write('index.html',home)
write('publications.bib','\n'.join(references))
write('publications.json',json.dumps([csl(p) for p in papers]+patent_records,indent=2,ensure_ascii=False)+'\n')
write('llms.txt','\n'.join(md+['','## References','',f'- [CSL JSON]({SITE}publications.json)',f'- [BibTeX]({SITE}publications.bib)','']))
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
      ''.join(f'  <url><loc>{esc(url)}</loc></url>\n' for url in urls)+'</urlset>\n')
write('robots.txt','User-agent: *\nAllow: /\n\nSitemap: '+SITE+'sitemap.xml\n')
