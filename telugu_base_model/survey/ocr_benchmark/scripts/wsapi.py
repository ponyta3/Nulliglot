"""Minimal polite MediaWiki API client (generic UA, maxlag, backoff on 429/5xx)."""
import json, time, urllib.parse, urllib.request, urllib.error
UA = "corpus-survey/1.0"
def get(url, params=None, raw=False, tries=8, timeout=120):
    if params: url = url + "?" + urllib.parse.urlencode(params)
    for a in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
            if raw: return b
            j = json.loads(b)
            if "error" in j and j["error"].get("code") == "maxlag":
                time.sleep(5); continue
            return j
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            wait = int(e.headers.get("Retry-After") or 0) or 10 * (a + 1)
            time.sleep(min(wait, 120))
        except Exception as e:
            time.sleep(5 * (a + 1))
    raise RuntimeError("failed " + url[:200])
def api(site="te.wikisource.org", **p):
    p.update(format="json", formatversion=2, maxlag=5)
    return get(f"https://{site}/w/api.php", p)
