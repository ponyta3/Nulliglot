import sys,re,subprocess,collections,json
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def get(u,t=40):
    try:
        return subprocess.run(['curl','-sLk','-m',str(t),'-A',UA,u],capture_output=True).stdout.decode('utf-8','replace')
    except Exception as e: return ''
base=sys.argv[1].rstrip('/')
x=get(base+'/oai?verb=ListRecords&metadataPrefix=oai_dc')
size=re.search(r'completeListSize="(\d+)"',x)
recs=re.findall(r'(?s)<record>.*?</record>',x)
rights=collections.Counter(); langs=collections.Counter(); kat=0
for r in recs:
    for v in set(re.findall(r'<dc:rights[^>]*>([^<]*)',r)): rights[v[:90]]+=1
    for v in re.findall(r'<dc:language[^>]*>([^<]*)',r): langs[v]+=1
    if re.search(r'<dc:(title|description)[^>]*>[^<]*[ა-ჿ]{4}',r): kat+=1
ab=get(base+'/about')
cc=sorted(set(re.findall(r'creativecommons\.org/licenses/([a-z-]+/\d\.\d)',ab)))
ccsub=sorted(set(re.findall(r'creativecommons\.org/licenses/([a-z-]+/\d\.\d)',get(base+'/about/submissions'))))
print(json.dumps(dict(base=base,size=size.group(1) if size else (len(recs) if recs else None),n=len(recs),kat_meta=kat,langs=dict(langs),rights=dict(rights.most_common(4)),cc_about=cc,cc_sub=ccsub),ensure_ascii=False))
