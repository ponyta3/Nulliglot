import sys,re,subprocess,json
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def get(u,t=30):
    try: return subprocess.run(['curl','-sLk','-m',str(t),'-A',UA,u],capture_output=True).stdout.decode('utf-8','replace')
    except Exception: return ''
cc=lambda s: sorted(set(re.findall(r'creativecommons\.org/licenses/([a-z-]+)/',s)))
base=sys.argv[1].rstrip('/')
h=get(base); cur=get(base+'/issue/current')
arts=re.findall(r'href="([^"]*/article/view/\d+)"',cur+h)
a=get(arts[0]) if arts else ''
arc=get(base+'/issue/archive')
iss=re.findall(r'href="([^"]*/issue/view/\d+)"',arc)
old=''
if iss:
    o=get(iss[-1]); oa=re.findall(r'href="([^"]*/article/view/\d+)"',o)
    if oa: old=get(oa[0])
gal=sorted(set(re.findall(r'galley-link[^"]*"|obj_galley_link ([a-z]+)',a)))
print(json.dumps(dict(base=base,home=cc(h),art=cc(a),old=cc(old),nissues=len(set(iss)),arturl=arts[0] if arts else None)))
