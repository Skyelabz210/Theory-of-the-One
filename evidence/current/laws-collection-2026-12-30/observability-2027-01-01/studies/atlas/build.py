from checks import *
html=Path('viewer.in').read_text()
for k,v in [('DB',json.load(open('atlas.json'))),('W',W),('CMP',ln),('SEEDS',{k:seed(p) for k,p in programs.items()})]:
    html=html.replace('__'+k+'__',json.dumps(v,ensure_ascii=False))
Path('CRAM_Atlas.html').write_text(html)
