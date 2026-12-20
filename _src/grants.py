"""Create a public page and bibliographic records for each published grant."""
from datetime import date
from html import escape as esc
from pathlib import Path
from string import Template
import json

TEMPLATE = Template(Path(__file__).with_name('patent.html').read_text())

def grant_page(p, url, person, nav, theme, related, jsonld):
    inventors = ', '.join(p['authors'])
    issued = date.fromisoformat(p['date'])
    filed = date.fromisoformat(p['filed'])
    number, title, source = p['number'], p['title'], p['source']
    key = p['slug']
    bib = f"""@misc{{{key},
  title = {{{{{title}}}}},
  author = {{{' and '.join(p['authors'])}}},
  year = {{{issued.year}}},
  howpublished = {{U.S. Patent {p['display'].removeprefix('US ')}}},
  number = {{{number}}},
  url = {{{source}}}
}}
"""
    names = [name.rsplit(' ',1) for name in p['authors']]
    record = {'id':key, 'type':'patent', 'title':title, 'number':number,
              'authority':'United States Patent and Trademark Office', 'jurisdiction':'US',
              'issued':{'date-parts':[[issued.year,issued.month,issued.day]]},
              'submitted':{'date-parts':[[filed.year,filed.month,filed.day]]},
              'author':[{'given':g,'family':f} for g,f in names], 'URL':source,
              'keyword':p['topics']}
    people = [{**person, 'name':name,'alternateName':person['name']} if name=='Jay Manishbhai Desai'
              else {'@type':'Person','name':name} for name in p['authors']]
    obj={'@type':'CreativeWork','@id':url+'#patent','url':url,'name':title,'genre':'US patent',
         'creator':people,'identifier':number,'datePublished':p['date'],'inLanguage':'en',
         'description':p['description'],'keywords':p['topics'].split(', '),'sameAs':source,
         'publisher':{'@type':'Organization','name':record['authority']},
         'encoding':{'@type':'MediaObject','encodingFormat':'application/pdf','contentUrl':p['pdf']}}
    fields=[('title',title), *[('author',a) for a in p['authors']],
            ('publication_date',p['date'].replace('-','/')),('patent_number',number),
            ('publisher',record['authority']),('language','en')]
    tags=[f'<meta name="citation_{k}" content="{esc(v)}">' for k,v in fields]
    html=TEMPLATE.substitute({k:esc(v) for k,v in p.items() if isinstance(v,str)},
                            url=url,metadata='\n    '.join(tags+[jsonld(obj)]),nav=nav,theme=theme,
                            related=related,bib=esc(bib.strip()),inventors=esc(inventors),
                            issued=issued.strftime('%B %d, %Y').replace(' 0',' '),
                            filing=filed.strftime('%B %d, %Y').replace(' 0',' '))
    return html,bib,record
