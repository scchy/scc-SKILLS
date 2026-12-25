#!/usr/bin/env python3
"""Fallback web/paper search and page fetch for environments without usable host web tools.

Stdlib only; the optional `ddgs` package improves web search when installed in the
running interpreter. Host-native WebSearch / FetchURL (or equivalent MCP) tools are
preferred whenever available; use this script only as a fallback or inside an ADK
sandbox via run_skill_script.

Modes:
    search   web search (`--engine auto|ddgs|bing`), optionally restricted to `--site` domains
    papers   scholarly paper search (`--source auto|crossref|arxiv`: Crossref, fallback arXiv)
    fetch    open an http(s) URL and extract readable text plus meta description/date

Examples:
    python3 websearch.py --mode search --query "zone of proximal development" --freshness y
    python3 websearch.py --mode search --query "Vygotsky" --site x.com,twitter.com
    python3 websearch.py --mode papers --query "zone of proximal development" --freshness y
    python3 websearch.py --mode fetch --url https://example.org/article --max-chars 6000

Contract: stdout is exactly one single-line JSON object. Success has "status": "ok";
failure prints {"status": "error", "error": ...} and exits non-zero. Logs go to stderr.
HTTP_PROXY / HTTPS_PROXY environment variables are honoured when set.
"""
from __future__ import annotations

import argparse
import email.utils
import html
import json
import re
import sys
import threading
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from datetime import date, timedelta

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
ACCEPT = 'text/html,application/xhtml+xml,application/xml;q=0.9,application/json;q=0.8,*/*;q=0.7'
MAX_BYTES = 3_000_000
MAX_DECOMPRESSED = 15_000_000
MIN_TEXT_CHARS = 80


class Fail(Exception):
    pass


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False))


def decode_transfer(data, enc):
    enc = (enc or '').lower()
    try:
        if 'gzip' in enc:
            return zlib.decompress(data, 16 + zlib.MAX_WBITS)[:MAX_DECOMPRESSED]
        if 'deflate' in enc:
            try:
                return zlib.decompress(data)[:MAX_DECOMPRESSED]
            except zlib.error:
                return zlib.decompress(data, -zlib.MAX_WBITS)[:MAX_DECOMPRESSED]
    except zlib.error as e:
        raise Fail(f'failed to decompress {enc} response: {e}') from e
    return data


def http_get(url, timeout=20):
    box = {}

    def run():
        req = urllib.request.Request(url, headers={
            'User-Agent': UA,
            'Accept': ACCEPT,
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip',
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - user-supplied URLs
                hdrs = {k.lower(): v for k, v in r.headers.items()}
                data = decode_transfer(r.read(MAX_BYTES), hdrs.get('content-encoding', ''))
                box['res'] = (r.geturl(), r.status, hdrs, data)
        except Fail as e:
            box['fail'] = e
        except Exception as e:  # URLError, HTTPError, timeout
            box['err'] = e

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(timeout + 5)
    if 'res' in box:
        return box['res']
    if 'fail' in box:
        raise box['fail']
    if 'err' in box:
        e = box['err']
        code = getattr(e, 'code', None)
        label = f'HTTP {code}' if code is not None else type(e).__name__
        raise Fail(f'{label}: {str(e)[:160]}') from e
    raise Fail(f'timeout after {timeout + 5:.0f} s (unreachable)')


def strip_tags(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or ''))).strip()


def cutoff_date(freshness):
    days = {'d': 1, 'w': 7, 'm': 30, 'y': 365}[freshness]
    return (date.today() - timedelta(days=days)).isoformat()


def clean_result_url(raw):
    raw = html.unescape((raw or '').strip())
    if not raw:
        return None
    if raw.startswith('/'):
        raw = urllib.parse.urljoin('https://duckduckgo.com', raw)
    parts = urllib.parse.urlsplit(raw)
    qs = urllib.parse.parse_qs(parts.query)
    if qs.get('uddg'):
        raw = qs['uddg'][0]
        parts = urllib.parse.urlsplit(raw)
    if parts.scheme not in ('http', 'https') or not parts.netloc:
        return None
    if 'bing.com' in parts.netloc and parts.path.startswith('/aclick'):
        return None
    return raw


def validate_n(n, default):
    n = default if n is None else n
    if n < 1 or n > 50:
        raise Fail('--n must be between 1 and 50')
    return n


def require_query(a):
    q = (a.query or '').strip()
    if not q:
        raise Fail(f'--query is required for --mode {a.mode}')
    return q


def search_ddgs(query, n, freshness):
    try:
        from ddgs import DDGS
    except ImportError as e:
        raise Fail('ddgs package not installed in this Python interpreter') from e
    kw = {'query': query, 'max_results': n}
    if freshness:
        kw['timelimit'] = freshness
    try:
        raw = list(DDGS().text(**kw))
    except Exception as e:
        raise Fail(f'ddgs query failed ({type(e).__name__}: {str(e)[:120]})') from e
    out, seen = [], set()
    for x in raw:
        url = clean_result_url(x.get('href') or x.get('url'))
        if not url or url in seen:
            continue
        seen.add(url)
        out.append({'title': x.get('title') or '', 'url': url, 'snippet': x.get('body') or '', 'date': x.get('date')})
        if len(out) >= n:
            break
    return out


def search_bing_rss(query, n, freshness):
    params = {'q': query, 'format': 'rss', 'count': n}
    url = 'https://www.bing.com/search?' + urllib.parse.urlencode(params)
    _, status, _, data = http_get(url, timeout=15)
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise Fail(f'Bing RSS returned non-XML response (HTTP {status})') from e
    min_date = cutoff_date(freshness) if freshness else None
    out, seen = [], set()
    for item in root.findall('.//item'):
        link = clean_result_url(item.findtext('link'))
        if not link or link in seen:
            continue
        pub = None
        raw_pub = item.findtext('pubDate')
        if raw_pub:
            try:
                pub = email.utils.parsedate_to_datetime(raw_pub).date().isoformat()
            except (TypeError, ValueError):
                pub = None
        if min_date and pub is not None and pub < min_date:
            continue
        seen.add(link)
        out.append({
            'title': strip_tags(item.findtext('title')),
            'url': link,
            'snippet': strip_tags(item.findtext('description')),
            'date': pub,
        })
        if len(out) >= n:
            break
    return out


def search_web(query, n, freshness, engine):
    if engine == 'ddgs':
        return {'engine': 'ddgs', 'results': search_ddgs(query, n, freshness), 'warning': None}
    if engine == 'bing':
        results = search_bing_rss(query, n, freshness)
        warning = 'Bing RSS items usually lack publication dates; freshness window not strictly verified' if freshness else None
        return {'engine': 'bing', 'results': results, 'warning': warning}

    ddgs_err = None
    try:
        results = search_ddgs(query, n, freshness)
        return {'engine': 'ddgs', 'results': results, 'warning': None}
    except Fail as e:
        ddgs_err = str(e)
    try:
        results = search_bing_rss(query, n, freshness)
    except Fail as e:
        raise Fail(f'web search failed on all engines: ddgs=({ddgs_err}); bing=({e})') from e
    if not results:
        raise Fail(f'ddgs failed ({ddgs_err}) and Bing RSS fallback returned 0 results')
    print(f'warning: ddgs unavailable, fell back to Bing RSS ({ddgs_err})', file=sys.stderr)
    warning = 'fell back to Bing RSS; check result relevance carefully before use'
    if freshness:
        warning += '; Bing RSS lacks publication dates so freshness was not strictly verified'
    return {'engine': 'bing', 'results': results, 'warning': warning}


def host_in_domains(url, domains):
    host = urllib.parse.urlsplit(url).netloc.lower().split(':')[0]
    return any(host == d or host.endswith('.' + d) for d in domains)


def parse_domains(raw):
    if not raw:
        return None
    domains = []
    for part in re.split(r'[,，]', raw):
        d = part.strip().lower()
        if not d:
            continue
        if '://' in d:
            d = urllib.parse.urlsplit(d).netloc.split(':')[0]
        if d.startswith('www.'):
            d = d[4:]
        if not re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}', d):
            raise Fail(f'invalid --site domain: {part}')
        if d not in domains:
            domains.append(d)
    return domains or None


def cmd_search(a):
    query = require_query(a)
    n = validate_n(a.n, 8)
    domains = parse_domains(a.site)
    if not domains:
        r = search_web(query, n, a.freshness, a.engine)
        res = {'mode': 'search', 'engine': r['engine'], 'query': query, 'count': len(r['results']), 'results': r['results']}
        if r.get('warning'):
            res['warning'] = r['warning']
        return res

    merged, seen, engines, warnings, errors = [], set(), [], [], []
    for domain in domains:
        try:
            r = search_web(f'site:{domain} {query}', n, a.freshness, a.engine)
        except Fail as e:
            errors.append(f'{domain}: {e}')
            continue
        if r['engine'] not in engines:
            engines.append(r['engine'])
        if r.get('warning') and r['warning'] not in warnings:
            warnings.append(r['warning'])
        for item in r['results']:
            url = item.get('url')
            if not url or not host_in_domains(url, domains) or url in seen:
                continue
            seen.add(url)
            merged.append(item)
            if len(merged) >= n:
                break
        if len(merged) >= n:
            break
    if not merged:
        detail = '; '.join(errors) if errors else 'web index returned no matching pages on those domains (it may ignore site: operators)'
        raise Fail(f'--site search found 0 verifiable on-domain results ({detail}); use host native search tools or broaden query')
    warnings.append('results are from search-engine snippets/index, not opened pages; open URLs to verify content before citing')
    res = {'mode': 'search', 'engine': '+'.join(engines), 'query': query, 'site': domains, 'count': len(merged), 'results': merged}
    res['warning'] = '; '.join(warnings)
    return res


def crossref_date(item):
    dp = (item.get('published') or item.get('issued') or {}).get('date-parts') or []
    parts = dp[0] if dp and dp[0] else []
    if not parts:
        return None
    return '-'.join(str(p).zfill(2) for p in [parts[0]] + list(parts[1:3]))


def search_crossref(query, n, freshness):
    params = {'query': query, 'rows': n, 'sort': 'relevance'}
    if freshness:
        params['filter'] = 'from-pub-date:' + cutoff_date(freshness)
    url = 'https://api.crossref.org/works?' + urllib.parse.urlencode(params)
    try:
        _, _, _, data = http_get(url, timeout=20)
        payload = json.loads(data)
        items = payload['message']['items']
    except (KeyError, TypeError, ValueError) as e:
        raise Fail(f'Crossref response parse failed: {type(e).__name__}') from e
    except Fail as e:
        raise Fail(f'Crossref request failed: {e}') from e
    out = []
    for it in items:
        titles = it.get('title') or []
        venues = it.get('container-title') or []
        authors = []
        for au in it.get('author') or []:
            name = ' '.join(p for p in (au.get('given'), au.get('family')) if p).strip()
            if name:
                authors.append(name)
        doi = it.get('DOI')
        out.append({
            'title': titles[0] if titles else '',
            'url': it.get('URL') or (f'https://doi.org/{doi}' if doi else ''),
            'doi': doi,
            'authors': authors,
            'venue': venues[0] if venues else '',
            'type': it.get('type'),
            'snippet': strip_tags(it.get('abstract'))[:800],
            'date': crossref_date(it),
        })
    return [x for x in out if x['url']]


def search_arxiv(query, n, freshness):
    params = {'search_query': 'all:' + query, 'max_results': max(n * 2, n), 'sortBy': 'relevance'}
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(params)
    try:
        _, _, _, data = http_get(url, timeout=20)
    except Fail as e:
        raise Fail(f'arXiv API request failed: {e}') from e
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise Fail(f'arXiv API returned non-XML response (possibly rate-limited): {e}') from e
    ns = {'a': 'http://www.w3.org/2005/Atom'}
    min_date = cutoff_date(freshness) if freshness else None
    out = []
    for e in root.findall('a:entry', ns):
        pub_date = (e.findtext('a:published', '', ns) or '')[:10]
        if min_date and pub_date < min_date:
            continue
        authors = [x.findtext('a:name', '', ns).strip() for x in e.findall('a:author', ns) if x.findtext('a:name', '', ns)]
        out.append({
            'title': ' '.join(e.findtext('a:title', '', ns).split()),
            'url': e.findtext('a:id', '', ns).replace('http://arxiv.org/', 'https://arxiv.org/', 1),
            'doi': None,
            'authors': authors,
            'venue': 'arXiv',
            'type': 'preprint',
            'snippet': ' '.join(e.findtext('a:summary', '', ns).split())[:800],
            'date': pub_date or None,
        })
        if len(out) >= n:
            break
    return out


def cmd_papers(a):
    query = require_query(a)
    n = validate_n(a.n, 5)
    warning = None
    if a.source == 'crossref':
        results = search_crossref(query, n, a.freshness)
        source = 'crossref'
    elif a.source == 'arxiv':
        results = search_arxiv(query, n, a.freshness)
        source = 'arxiv'
    else:
        try:
            results = search_crossref(query, n, a.freshness)
            source = 'crossref'
        except Fail as e:
            crossref_err = str(e)
            print(f'warning: Crossref failed, trying arXiv ({crossref_err})', file=sys.stderr)
            results = search_arxiv(query, n, a.freshness)
            source = 'arxiv'
            if not results:
                raise Fail(f'paper search failed: Crossref=({crossref_err}); arXiv fallback returned 0 results')
            warning = f'Crossref failed ({crossref_err}); fell back to arXiv'
    res = {'mode': 'papers', 'engine': source, 'query': query, 'count': len(results), 'results': results}
    if warning:
        res['warning'] = warning
    return res


def decode_body(data, ctype):
    m = re.search(r'charset=["\']?([\w-]+)', ctype or '', re.I)
    if not m:
        m = re.search(rb'<meta[^>]+charset=["\']?([\w-]+)', data[:4096], re.I)
        charset = m.group(1).decode('ascii', 'ignore') if m else 'utf-8'
    else:
        charset = m.group(1)
    try:
        return data.decode(charset, 'replace')
    except LookupError:
        return data.decode('utf-8', 'replace')


def meta_content(s, names):
    for m in re.finditer(r'(?is)<meta\b[^>]*>', s):
        tag = m.group(0)
        nm = re.search(r'(?i)\b(?:name|property)\s*=\s*["\']([^"\']+)["\']', tag)
        if not nm or nm.group(1).strip().lower() not in names:
            continue
        cm = re.search(r'(?i)\bcontent\s*=\s*"([^"]*)"', tag) or re.search(r"(?i)\bcontent\s*=\s*'([^']*)'", tag)
        if cm and cm.group(1).strip():
            return html.unescape(cm.group(1)).strip()
    return None


def html_to_text(s):
    title_m = re.search(r'(?is)<title[^>]*>(.*?)</title>', s)
    title = strip_tags(title_m.group(1)) if title_m else None
    desc = meta_content(s, ('description', 'og:description', 'twitter:description'))
    pub = meta_content(s, ('article:published_time', 'publishdate', 'pubdate', 'date', 'og:release_date'))
    s = re.sub(r'(?is)<!--.*?-->', ' ', s)
    s = re.sub(r'(?is)<(script|style|noscript|svg|head|template)\b[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?i)</?(?:p|div|br|li|ul|ol|h[1-6]|section|article|tr|table|blockquote|pre)\b[^>]*>', '\n', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    s = html.unescape(s)
    lines = [' '.join(line.split()) for line in s.splitlines()]
    return title, '\n'.join(line for line in lines if line), (desc[:1000] if desc else None), pub


def cmd_fetch(a):
    url = (a.url or '').strip()
    if not url:
        raise Fail('--url is required for --mode fetch')
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ('http', 'https') or not parts.netloc:
        raise Fail(f'invalid http(s) URL: {url}')
    if a.max_chars < 1 or a.max_chars > 50000:
        raise Fail('--max-chars must be between 1 and 50000')
    final, status, headers, data = http_get(url, timeout=20)
    ctype = headers.get('content-type', '')
    if ctype and not any(k in ctype.lower() for k in ('html', 'xml', 'text/plain', 'text/markdown')):
        raise Fail(f'unsupported content type ({ctype.split(";")[0].strip()}); open PDF/binary with a native reader tool or cite a readable HTML version instead')
    title, text, desc, pub = html_to_text(decode_body(data, ctype))
    if len(text) < MIN_TEXT_CHARS:
        raise Fail(f'extracted text too short ({len(text)} chars, HTTP {status}); page may be blocked, require login/JS, or be empty')
    res = {
        'mode': 'fetch', 'url': url, 'final_url': final, 'http_status': status,
        'title': title, 'chars': len(text), 'truncated': len(text) > a.max_chars, 'text': text[:a.max_chars],
    }
    if desc:
        res['meta_description'] = desc
    if pub:
        res['meta_published_time'] = pub
    return res


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--mode', required=True, choices=['search', 'papers', 'fetch'])
    ap.add_argument('--query', help='search query (required for search and papers)')
    ap.add_argument('--site', help='comma-separated domains to restrict search to, e.g. bilibili.com or x.com,twitter.com')
    ap.add_argument('--n', type=int, default=None, help='max results (default: 8 for search, 5 for papers; range 1-50)')
    ap.add_argument('--freshness', choices=['d', 'w', 'm', 'y'], help='recency window: d=1 day, w=7 days, m=30 days, y=365 days')
    ap.add_argument('--engine', choices=['auto', 'ddgs', 'bing'], default='auto', help='web search engine (default auto: ddgs if available, else Bing RSS)')
    ap.add_argument('--source', choices=['auto', 'crossref', 'arxiv'], default='auto', help='paper source (default auto: Crossref then arXiv)')
    ap.add_argument('--url', help='http(s) URL for --mode fetch')
    ap.add_argument('--max-chars', type=int, default=6000, help='max characters returned by fetch (default 6000, 1-50000)')
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    try:
        fn = {'search': cmd_search, 'papers': cmd_papers, 'fetch': cmd_fetch}[a.mode]
        res = fn(a)
        res['status'] = 'ok'
        emit(res)
        return 0
    except Fail as e:
        emit({'status': 'error', 'mode': a.mode, 'error': str(e)})
        return 1
    except Exception as e:
        emit({'status': 'error', 'mode': a.mode, 'error': f'{type(e).__name__}: {str(e)[:200]}'})
        return 1


if __name__ == '__main__':
    sys.exit(main())
