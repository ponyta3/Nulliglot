import sys,re,subprocess,html
u=sys.argv[1]
t=subprocess.run(['curl','-sL','-m','30','-A','Mozilla/5.0 Chrome/120',u],capture_output=True).stdout.decode('utf-8','replace')
m=re.search(r'This post is licensed under:\s*(?:<[^>]+>\s*)*([^<]+)',t) or re.search(r'Licence\s*(?:<[^>]+>\s*)*([^<]+)',t)
cc=sorted(set(re.findall(r'creativecommons\.org/licenses/([a-z-]+/[0-9.]+)',t)))
body=re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>',' ',t); body=html.unescape(re.sub(r'<[^>]+>',' ',body))
kw=len(re.findall(r'[ა-ჿ]+',body))
tr='TR' if re.search(r'თარგმნ|თარგმანი|მთარგმნელი|Translat',body) else ''
print('\t'.join([u,(m.group(1).strip() if m else 'NA'),','.join(cc),str(kw),tr]))
