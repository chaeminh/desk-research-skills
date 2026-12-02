#!/usr/bin/env python3
"""One entry point for the research data APIs: OpenDART, ECOS, KOSIS, SEC EDGAR, FRED.

Keys are read only from environment variables and are never printed:
  DART_API_KEY   OpenDART  (https://opendart.fss.or.kr)
  ECOS_API_KEY   한국은행 ECOS (https://ecos.bok.or.kr/api)
  KOSIS_API_KEY  통계청 KOSIS (https://kosis.kr/openapi)
  FRED_API_KEY   FRED      (https://fred.stlouisfed.org/docs/api/api_key.html)
  SEC_USER_AGENT SEC EDGAR "Name email" (no key; SEC requires contact info)

Usage:
  fetch_api.py check
  fetch_api.py dart  <endpoint.json> k=v ...        e.g. dart fnlttSinglAcnt.json corp_code=00126380 bsns_year=2025 reprt_code=11011
  fetch_api.py dart  corpcode <회사명>               look up corp_code (cached corpCode.xml)
  fetch_api.py ecos  <Service> <segment> ...        e.g. ecos StatisticSearch 1 100 722Y001 M 202401 202412 0101000
  fetch_api.py kosis <path.do> k=v ...              e.g. kosis statisticsSearch.do method=getList searchNm=인구
  fetch_api.py fred  <path> k=v ...                 e.g. fred series/observations series_id=GDP observation_start=2020-01-01
  fetch_api.py sec   <path or URL>                  e.g. sec submissions/CIK0000320193.json
  fetch_api.py sec   ticker <TICKER>                look up the 10-digit CIK

Options (anywhere): --out FILE  write the JSON response to FILE instead of stdout.
Each call also prints "LOG URL: ..." to stderr: a key-free, human-readable page to cite in research_log.json.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

CACHE = os.path.expanduser("~/.cache/research-apis")
TIMEOUT = 60

KEYS = {
    "dart": ("DART_API_KEY", "https://opendart.fss.or.kr  → 인증키 신청 (무료)"),
    "ecos": ("ECOS_API_KEY", "https://ecos.bok.or.kr/api  → 인증키 신청 (무료)"),
    "kosis": ("KOSIS_API_KEY", "https://kosis.kr/openapi  → 활용신청 (무료)"),
    "fred": ("FRED_API_KEY", "https://fred.stlouisfed.org/docs/api/api_key.html (무료, 계정 필요)"),
    "sec": ("SEC_USER_AGENT", '키 없음. 연락처만: export SEC_USER_AGENT="이름 이메일"'),
}


class ApiError(Exception):
    pass


def secret_values():
    return [os.environ[v] for v, _ in KEYS.values() if os.environ.get(v)]


def mask(text):
    text = str(text)
    for s in secret_values():
        if len(s) >= 4:
            text = text.replace(s, "***").replace(urllib.parse.quote(s), "***")
    return text


def need(api):
    var, how = KEYS[api]
    val = os.environ.get(var, "").strip()
    if not val:
        raise ApiError("%s is not set. Get it at: %s\nThen add to ~/.zshrc:  export %s=...  and open a new terminal."
                       % (var, how, var))
    return val


def http_get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "research-skill/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read()[:500].decode("utf-8", "replace")
        raise ApiError("HTTP %s from %s\n%s" % (exc.code, mask(url), mask(body)))
    except urllib.error.URLError as exc:
        raise ApiError("Network error for %s: %s" % (mask(url), mask(exc.reason)))


def as_json(raw, url):
    try:
        return json.loads(raw.decode("utf-8"))
    except ValueError:
        raise ApiError("Response from %s is not JSON:\n%s" % (mask(url), mask(raw[:500].decode("utf-8", "replace"))))


def kv(args):
    params = {}
    for a in args:
        if "=" not in a:
            raise ApiError("Expected key=value, got %r" % a)
        k, v = a.split("=", 1)
        params[k] = v
    return params


# ---------------------------------------------------------------- OpenDART
def dart(args):
    key = need("dart")
    if not args:
        raise ApiError("dart: give an endpoint, e.g. fnlttSinglAcnt.json, or 'corpcode <회사명>'")
    if args[0] == "corpcode":
        return dart_corpcode(key, " ".join(args[1:]))
    endpoint, params = args[0], kv(args[1:])
    params["crtfc_key"] = key
    url = "https://opendart.fss.or.kr/api/%s?%s" % (endpoint, urllib.parse.urlencode(params))
    data = as_json(http_get(url), url)
    status = str(data.get("status", "000"))
    if status not in ("000", "013"):  # 013 = no data, a valid answer
        raise ApiError("OpenDART status %s: %s" % (status, data.get("message")))
    log = "https://dart.fss.or.kr"
    rows = data.get("list") or []
    if rows and isinstance(rows, list) and rows[0].get("rcept_no"):
        log = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=%s" % rows[0]["rcept_no"]
    return data, log


def dart_corpcode(key, name):
    if not name:
        raise ApiError("dart corpcode: give a company name")
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "dart_corpcode.xml")
    if not os.path.exists(path) or time.time() - os.path.getmtime(path) > 7 * 86400:
        url = "https://opendart.fss.or.kr/api/corpCode.xml?crtfc_key=%s" % key
        raw = http_get(url)
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                xml = z.read(z.namelist()[0])
        except zipfile.BadZipFile:
            raise ApiError("OpenDART corpCode did not return a zip:\n%s" % mask(raw[:300].decode("utf-8", "replace")))
        with open(path, "wb") as fh:
            fh.write(xml)
    root = ET.parse(path).getroot()
    hits = []
    for el in root.iter("list"):
        corp = (el.findtext("corp_name") or "").strip()
        if name.replace(" ", "") in corp.replace(" ", ""):
            hits.append({"corp_code": el.findtext("corp_code"), "corp_name": corp,
                         "stock_code": (el.findtext("stock_code") or "").strip()})
    hits.sort(key=lambda h: (not h["stock_code"], len(h["corp_name"])))  # listed, exact-ish first
    return {"query": name, "matches": hits[:20]}, "https://dart.fss.or.kr"


# ---------------------------------------------------------------- ECOS
def ecos(args):
    key = need("ecos")
    if not args:
        raise ApiError("ecos: give a service, e.g. StatisticSearch, StatisticTableList, StatisticItemList, KeyStatisticList")
    service, segs = args[0], [urllib.parse.quote(s, safe="") for s in args[1:]]
    url = "https://ecos.bok.or.kr/api/%s/%s/json/kr/%s" % (service, key, "/".join(segs))
    data = as_json(http_get(url), url)
    if "RESULT" in data:  # ECOS reports errors and "no data" this way
        raise ApiError("ECOS %s: %s" % (data["RESULT"].get("CODE"), data["RESULT"].get("MESSAGE")))
    return data, "https://ecos.bok.or.kr"


# ---------------------------------------------------------------- KOSIS
def kosis(args):
    key = need("kosis")
    if not args:
        raise ApiError("kosis: give a path, e.g. statisticsSearch.do or Param/statisticsParameterData.do")
    path, params = args[0], kv(args[1:])
    params.setdefault("method", "getList")
    params.update({"apiKey": key, "format": "json", "jsonVD": "Y"})
    url = "https://kosis.kr/openapi/%s?%s" % (path, urllib.parse.urlencode(params))
    data = as_json(http_get(url), url)
    if isinstance(data, dict) and data.get("err"):
        raise ApiError("KOSIS err %s: %s" % (data.get("err"), data.get("errMsg")))
    log = "https://kosis.kr"
    if params.get("orgId") and params.get("tblId"):
        log = "https://kosis.kr/statHtml/statHtml.do?orgId=%s&tblId=%s" % (params["orgId"], params["tblId"])
    return data, log


# ---------------------------------------------------------------- FRED
def fred(args):
    key = need("fred")
    if not args:
        raise ApiError("fred: give a path, e.g. series/observations, series, series/search")
    path, params = args[0].strip("/"), kv(args[1:])
    params.update({"api_key": key, "file_type": "json"})
    url = "https://api.stlouisfed.org/fred/%s?%s" % (path, urllib.parse.urlencode(params))
    data = as_json(http_get(url), url)
    log = "https://fred.stlouisfed.org"
    if params.get("series_id"):
        log = "https://fred.stlouisfed.org/series/%s" % params["series_id"]
    return data, log


# ---------------------------------------------------------------- SEC EDGAR
def sec(args):
    ua = need("sec")
    if "@" not in ua:
        raise ApiError('SEC_USER_AGENT must contain a name and an email, e.g. "Jane Doe jane@example.com".')
    headers = {"User-Agent": ua, "Accept-Encoding": "identity"}
    if not args:
        raise ApiError("sec: give a data.sec.gov path, a full URL, or 'ticker <TICKER>'")
    if args[0] == "ticker":
        if len(args) < 2:
            raise ApiError("sec ticker: give a ticker, e.g. AAPL")
        url = "https://www.sec.gov/files/company_tickers.json"
        data = as_json(http_get(url, headers), url)
        t = args[1].upper()
        for row in data.values():
            if row.get("ticker", "").upper() == t:
                cik = "%010d" % int(row["cik_str"])
                return {"ticker": t, "cik": cik, "title": row.get("title")}, \
                    "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=%s" % cik
        raise ApiError("Ticker %s not found in SEC company_tickers.json" % t)
    target = args[0]
    url = target if target.startswith("http") else "https://data.sec.gov/%s" % target.lstrip("/")
    time.sleep(0.15)  # SEC fair-access limit: 10 requests/second
    data = as_json(http_get(url, headers), url)
    return data, "https://www.sec.gov/edgar/search/"


# ---------------------------------------------------------------- main
def check():
    out = {}
    for api, (var, how) in KEYS.items():
        out[api] = {"env": var, "set": bool(os.environ.get(var, "").strip()), "get_it": how}
    return out, ""


HANDLERS = {"dart": dart, "ecos": ecos, "kosis": kosis, "fred": fred, "sec": sec}


def main(argv):
    args = argv[1:]
    out_file = None
    if "--out" in args:
        i = args.index("--out")
        if i + 1 >= len(args):
            print("ERROR: --out needs a file path", file=sys.stderr)
            return 2
        out_file = args[i + 1]
        del args[i:i + 2]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    api = args[0]
    try:
        if api == "check":
            data, log = check()
        elif api in HANDLERS:
            data, log = HANDLERS[api](args[1:])
        else:
            raise ApiError("Unknown API %r. Use one of: check, %s" % (api, ", ".join(HANDLERS)))
    except ApiError as exc:
        print("ERROR: %s" % mask(exc), file=sys.stderr)
        return 1
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if out_file:
        with open(out_file, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("Saved %d bytes to %s" % (len(text), out_file))
    else:
        print(mask(text))
    if log:
        print("LOG URL: %s" % log, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
