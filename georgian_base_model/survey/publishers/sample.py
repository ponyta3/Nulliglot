import sys,re,subprocess,json,random,os,statistics,warnings
warnings.filterwarnings('ignore')
import fitz
random.seed(7)
def get(u,out=None):
    a=['curl','-sLk','-m','60','--max-filesize','40000000','-A','Mozilla/5.0 Chrome/120',u]
    if out: a+=['-o',out]
    r=subprocess.run(a,capture_output=True)
    return r.stdout.decode('utf-8','replace')
f=sys.argv[1]; allow_none=len(sys.argv)>2
d=json.load(open(f))
ok=[r for r in d if r['id'] and r['kat'] and (allow_none or any(l.split('/')[0] in('by','by-sa') for l in r['lic']))]
N=len(ok)
res=[]
for r in random.sample(ok,min(6,N)):
    u=r['id'][0]; p=get(u)
    gal=re.findall(r'href="([^"]+/article/view/\d+/\d+)"',p)
    gal=list(dict.fromkeys(gal))
    for gi,g in enumerate(gal[:2]):
        out='pdfs/'+re.sub(r'[^A-Za-z0-9]','_',g)[-60:]+'.pdf'
        get(g.replace('/view/','/download/'),out)
        try:
            doc=fitz.open(out); t=''.join(pg.get_text() for pg in doc)
            fonts=set()
            for pg in list(doc)[:3]:
                for fo in pg.get_fonts(): fonts.add(fo[3].split('+')[-1])
            ka=len(re.findall(r'[ა-ჿ]{2,}',t)); la=len(re.findall(r'[A-Za-z]{2,}',t))
            res.append((r['y'],gi,len(doc),ka,la,sorted(fonts)[:6]))
        except Exception as e:
            res.append((r['y'],gi,'ERR',0,0,str(e)[:40]))
print('##',f,'eligible Georgian-titled licensed records:',N)
for x in res: print('   ',x)
best=[max([x for x in res if x[0]==y and isinstance(x[2],int)] or [(0,0,0,0,0)],key=lambda x:x[3])[3] for y in set(x[0] for x in res)]
