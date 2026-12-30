#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

IGNORE_DIRS={".git","node_modules","dist","build","vendor","__pycache__"}
KNOWN={"user-agent","allow","disallow","sitemap","crawl-delay","host"}
SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'

def should_read(path: Path)->bool:
    name=path.name.lower()
    return name=="robots.txt" or (name.startswith("sitemap") and name.endswith(".xml"))

def read_file(path):
    try:
        return path, path.read_text(encoding='utf-8-sig'), None
    except (OSError, UnicodeError):
        return path, '', 'unreadable'

def iter_files(paths, stdin_text=None):
    if stdin_text is not None:
        yield Path("stdin"), stdin_text, None
    for raw in paths:
        p=Path(raw)
        if not p.exists(): yield p,"","missing"; continue
        if p.is_file():
            if should_read(p): yield read_file(p)
            else: yield p,'','unsupported'
            continue
        traversal_errors = []
        for directory, subdirs, names in os.walk(p, onerror=traversal_errors.append):
            subdirs[:] = [name for name in subdirs if name not in IGNORE_DIRS]
            for name in names:
                child = Path(directory) / name
                if should_read(child):
                    yield read_file(child)
        for error in traversal_errors:
            yield Path(error.filename or p), '', 'unreadable'

def add(findings,code,severity,path,line,message,excerpt):
    findings.append({"code":code,"severity":severity,"file":str(path),"line":line,"message":message,"excerpt":" ".join(str(excerpt).split())[:220]})

def scan_robots(path,text,findings,references=None):
    has_sitemap=False
    for lineno,line in enumerate(text.lstrip('\ufeff').splitlines(),1):
        stripped=line.split('#', 1)[0].strip()
        if not stripped or stripped.startswith("#"): continue
        if ":" not in stripped:
            add(findings,"RSV002","medium",path,lineno,"Robots directive line is malformed.",stripped); continue
        key,value=stripped.split(":",1); low=key.strip().lower(); val=value.strip()
        if low not in KNOWN:
            add(findings,"RSV002","low",path,lineno,"Unknown robots directive.",stripped)
        if low=="disallow" and val=="/":
            add(findings,"RSV001","high",path,lineno,"Root Disallow rule found; review its user-agent group and any Allow exceptions.",stripped)
        if low=="sitemap":
            has_sitemap=True
            try:
                local=Path(urlparse(val).path).name
            except ValueError:
                add(findings,"RSV006","medium",path,lineno,"Sitemap directive URL cannot be parsed.",val)
                continue
            if local and path.name!="stdin" and not (path.parent/local).exists():
                add(findings,"RSV004","low",path,lineno,"Sitemap directive points to a sibling file not present locally.",val)
            if local and path.name != "stdin" and references is not None:
                references.append((path, lineno, path.parent/local))
    if not has_sitemap:
        add(findings,"RSV003","medium",path,1,"robots.txt has no Sitemap directive.","missing Sitemap")

def split_tag(tag):
    if tag.startswith('{'):
        namespace, local = tag[1:].split('}', 1)
        return namespace, local
    return '', tag

def loc_texts(root, path, findings):
    namespace, kind = split_tag(root.tag)
    entry_name = 'url' if kind == 'urlset' else 'sitemap'
    entries = [node for node in root if split_tag(node.tag) == (namespace, entry_name)]
    if not entries:
        add(findings, 'RSV010', 'medium', path, 1, 'No direct sitemap entries found.', entry_name)
    for index, entry in enumerate(entries, 1):
        nodes = [node for node in entry if split_tag(node.tag) == (namespace, 'loc')]
        if len(nodes) != 1 or not (nodes[0].text or '').strip() or len(nodes[0]):
            add(findings, 'RSV010', 'medium', path, 1, 'Entry requires exactly one nonempty text-only loc child.', f'{entry_name} entry {index}')
        for node in nodes:
            if node.text and node.text.strip() and not len(node):
                yield node.text.strip()

def scan_sitemap(path,text,findings):
    try:
        root=ET.fromstring(text)
    except ET.ParseError as exc:
        add(findings,"RSV005","high",path,getattr(exc.position,"__getitem__",lambda i:1)(0) if hasattr(exc,"position") else 1,"Sitemap XML is not well formed.",str(exc)); return
    if root.tag.rsplit('}', 1)[-1] not in {'urlset', 'sitemapindex'}:
        add(findings,"RSV009","high",path,1,"XML root is not urlset or sitemapindex.",root.tag)
        return
    namespace, _ = split_tag(root.tag)
    if namespace != SITEMAP_NS:
        add(findings, 'RSV011', 'medium', path, 1, 'Sitemap root has a missing or unsupported namespace.', namespace or 'missing namespace')
        if namespace:
            return
    locs=list(loc_texts(root, path, findings)); schemes=set()
    for loc in locs:
        try:
            parsed=urlparse(loc)
        except ValueError:
            add(findings,"RSV006","medium",path,1,"Sitemap loc URL cannot be parsed.",loc)
            continue
        if not parsed.scheme or not parsed.netloc:
            add(findings,"RSV006","medium",path,1,"Sitemap loc is not an absolute URL with a scheme.",loc)
        if parsed.scheme in {"http","https"}: schemes.add(parsed.scheme)
    if len(locs)>50000 or len(text.encode("utf-8"))>52_428_800:
        add(findings,"RSV007","medium",path,1,"Sitemap exceeds common size or URL count guidance.",f"{len(locs)} URLs")
    if len(schemes)>1:
        add(findings,"RSV008","low",path,1,"Sitemap mixes http and https loc URLs.",", ".join(sorted(schemes)))

def scan(paths=None, stdin_text=None):
    paths=paths or []
    findings=[]; missing=[]; unreadable=[]; skipped=[]; scanned=0
    references=[]; examined=set(); unexamined=[]
    seen = set()
    for index, (path,text,error) in enumerate(iter_files(paths, stdin_text)):
        identity = ('stdin',) if stdin_text is not None and index == 0 else ('file', os.path.normcase(os.path.abspath(path)))
        if identity in seen: continue
        seen.add(identity)
        if error:
            target = missing if error == 'missing' else skipped if error == 'unsupported' else unreadable
            target.append(str(path))
            continue
        scanned+=1
        is_xml = path.name.lower().startswith("sitemap") or (path.name == "stdin" and text.lstrip('\ufeff \t\r\n').startswith('<'))
        if is_xml:
            scan_sitemap(path,text,findings)
            examined.add(os.path.normcase(os.path.abspath(path)))
        else:
            scan_robots(path,text,findings,references)
    for source, line, sibling in references:
        if os.path.normcase(os.path.abspath(sibling)) not in examined:
            add(findings, 'RSV012', 'low', source, line,
                'Referenced sitemap was not examined as a local sibling. No hosted URL was fetched; this is not proof of a live-site problem.', sibling.name)
            if str(sibling) not in unexamined: unexamined.append(str(sibling))
    return {"scanner":"robots-sitemap-validator","files_scanned":scanned,"missing_paths":missing,"unreadable_paths":unreadable,"skipped_paths":skipped,"unexamined_sitemaps":unexamined,"findings":findings}

def markdown_text(value):
    text = html.escape(' '.join(str(value).split()), quote=False)
    return re.sub(r'([\\`*_{}\[\]()#+.!|~])', r'\\\1', text)

def print_markdown(result):
    print("# Robots Sitemap Validator Report\n")
    print(f"Files scanned: {result['files_scanned']}\nFindings: {len(result['findings'])}\n")
    if not result['files_scanned']:
        print('No supported input was scanned; this is not a clean audit.\n')
    for key in ('missing_paths', 'unreadable_paths', 'skipped_paths', 'unexamined_sitemaps'):
        for path in result[key]:
            print(f'{key}: {markdown_text(path)}')
    for item in result["findings"]:
        print(f"## [{item['severity'].upper()}] {item['code']} - {markdown_text(item['file'])}:{item['line']}\n{markdown_text(item['message'])}\n")

def emit_report(result, format):
    if sys.stdout is None: return False
    try:
        if format == 'json': print(json.dumps(result, indent=2))
        else: print_markdown(result)
        sys.stdout.flush()
        return True
    except (OSError, UnicodeError, ValueError):
        try: print('Report output failed; do not treat this run as complete.', file=sys.stderr)
        except (OSError, UnicodeError, ValueError): pass
        return False

def main():
    ap=argparse.ArgumentParser(description="Read-only robots and sitemap validator.")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--format", choices=["markdown","json"], default="markdown")
    args=ap.parse_args(); stdin_text=sys.stdin.read() if args.stdin else None
    result=scan(args.paths, stdin_text)
    if not emit_report(result, args.format): return 2
    return 2 if not result['files_scanned'] or result['missing_paths'] or result['unreadable_paths'] or result['skipped_paths'] or result['unexamined_sitemaps'] else 0
if __name__=="__main__": sys.exit(main())
