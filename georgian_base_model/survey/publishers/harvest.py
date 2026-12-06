import sys,re,subprocess,collections,json,html
UA="Mozilla/5.0 Chrome/120"
def get(u,t=60):
    return subprocess.run(['curl','-sLk','-m',str(t),'-A',UA,u],capture_output=True).stdout.decode('utf-8','replace')
base=sys.argv[1].rstrip('/')
url=base+'/oai?verb=ListRecords&metadataPrefix=oai_dc'
tab=collections.Counter(); n=0; out=[]
for _ in range(40):
    x=get(url)
    for r in re.findall(r'(?s)<record>.*?</record>',x):
        if 'status="deleted"' in r: continue
        n+=1
        lic=sorted(set(m for m in re.findall(r'creativecommons\.org/licenses/([a-z-]+/[0-9.]+)',r))) or ['none']
        langs=sorted(set(re.findall(r'<dc:language[^>]*>([^<]*)',r)))
        yr=(re.findall(r'<dc:date[^>]*>(\d{4})',r) or ['?'])[0]
        kat=bool(re.search(r'<dc:title[^>]*>[^<]*[ა-ჿ]{3}',r))
        ident=[i for i in re.findall(r'<dc:identifier[^>]*>([^<]*)',r) if 'article/view' in i]
        fmt=sorted(set(re.findall(r'<dc:format[^>]*>([^<]*)',r)))
        tab[(yr,'+'.join(lic),'+'.join(langs),kat)]+=1
        out.append(dict(y=yr,lic=lic,langs=langs,kat=kat,id=ident[:1],fmt=fmt))
    m=re.search(r'<resumptionToken[^>]*>([^<]+)</resumptionToken>',x)
    if not m: break
    url=base+'/oai?verb=ListRecords&resumptionToken='+m.group(1)
name=re.sub(r'[^A-Za-z0-9]','_',base.replace('https://',''))
json.dump(out,open('h_'+name+'.json','w'))
agg=collections.Counter()
for (y,l,la,k),c in tab.items(): agg[(l,la,k)]+=c
yrs=sorted(set(k[0] for k in tab))
print('##',base,'records',n,'years',yrs[0] if yrs else '',yrs[-1] if yrs else '')
for k,c in agg.most_common(12): print('   ',c,k)
