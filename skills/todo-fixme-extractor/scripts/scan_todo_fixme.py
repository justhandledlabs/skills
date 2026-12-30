#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import io
import html
import os
import re
import sys
import tokenize
from pathlib import Path

EXTENSIONS={".py",".js",".ts",".jsx",".tsx",".go",".java",".rb",".php",".c",".cpp",".cs",".rs",".md"}
IGNORE_DIRS={"node_modules",".git","dist","build","vendor","__pycache__"}
TAGS=[("TDE001","TODO"),("TDE002","FIXME"),("TDE003","HACK"),("TDE004","XXX"),("TDE005","BUG"),("TDE006","OPTIMIZE")]
PATTERN=re.compile(r"\b("+"|".join(re.escape(t) for _,t in TAGS)+r")\b", re.I)
CODE_BY_TAG={tag:code for code,tag in TAGS}

def should_read(path: Path)->bool:
    return path.suffix.lower() in EXTENSIONS

def read_file(path):
    try:
        return path, path.read_text(encoding='utf-8-sig'), None
    except (OSError, UnicodeError):
        return path, '', 'unreadable'

def iter_files(paths):
    for raw in paths:
        p=Path(raw)
        if not p.exists(): yield p,"","missing"; continue
        if p.is_file():
            if should_read(p): yield read_file(p)
            else: yield p, '', 'unsupported'
            continue
        errors = []
        for directory, subdirs, names in os.walk(p, onerror=errors.append):
            subdirs[:] = sorted(name for name in subdirs if name not in IGNORE_DIRS)
            for name in sorted(names):
                child = Path(directory) / name
                if should_read(child): yield read_file(child)
        for error in errors:
            yield Path(error.filename or p), '', 'unreadable'

def comment_lines(path, text, parse_errors):
    if path.suffix.lower() == '.py':
        try:
            for token in tokenize.generate_tokens(io.StringIO(text).readline):
                if token.type == tokenize.ERRORTOKEN and token.string.strip():
                    parse_errors.append(str(path))
                    return
                if token.type == tokenize.COMMENT:
                    yield token.start[0], token.start[1], token.string, 'python-comment'
        except (tokenize.TokenError, IndentationError, SyntaxError):
            parse_errors.append(str(path))
        return
    try:
        import importlib.util
        spec=importlib.util.spec_from_file_location('todo_comment_parsers',Path(__file__).with_name('comment_parsers.py'))
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield from module.comment_lines(path.suffix.lower(),text)
    except (ImportError,OSError,ValueError,KeyError,RuntimeError) as exc:
        parse_errors.append(str(path))
    except Exception:
        # Includes subprocess timeout or a missing/incompatible native grammar.
        parse_errors.append(str(path))

def scan(paths):
    findings=[]; missing=[]; unreadable=[]; skipped=[]; unverified=[]; parse_errors=[]; scanned=0; counts={tag:0 for _,tag in TAGS}
    seen = set()
    for path,text,error in iter_files(paths):
        identity = os.path.normcase(os.path.abspath(path))
        if identity in seen: continue
        seen.add(identity)
        if error:
            target = missing if error == 'missing' else skipped if error == 'unsupported' else unreadable
            target.append(str(path))
            continue
        scanned+=1
        for lineno,column,line,source_kind in comment_lines(path, text, parse_errors):
            matches = list(PATTERN.finditer(line))
            for index, m in enumerate(matches):
                tag=m.group(1).upper(); counts[tag]+=1
                end = matches[index + 1].start() if index + 1 < len(matches) else len(line)
                excerpt = line[m.end():end].lstrip(' \t:').strip()
                findings.append({"code":CODE_BY_TAG[tag],"severity":"info","file":str(path),"line":lineno,"column":column+m.start()+1,"tag":tag,"source_kind":source_kind,"message":f"{tag} marker found.","excerpt":excerpt})
    incomplete = not scanned or any([missing, unreadable, skipped, unverified, parse_errors])
    return {"scanner":"todo-fixme-extractor","files_scanned":scanned,"missing_paths":missing,"unreadable_paths":unreadable,"skipped_paths":skipped,"unverified_comment_paths":unverified,"parse_errors":parse_errors,"coverage_complete":not incomplete,"counts":counts,"findings":findings}

def markdown_text(value):
    text = html.escape(' '.join(str(value).split()), quote=False)
    return re.sub(r'([\\`*_{}\[\]()#+.!|~])', r'\\\1', text)

def print_markdown(result):
    print("# TODO FIXME Extractor Report\n")
    print(f"Files scanned: {result['files_scanned']}\nFindings: {len(result['findings'])}\n")
    if not result['coverage_complete']:
        print('Input/comment coverage is incomplete; this is not a clean audit.\n')
    for key in ('missing_paths', 'unreadable_paths', 'skipped_paths', 'unverified_comment_paths'):
        for path in result[key]: print(f'{key}: {markdown_text(path)}')
    for path in result['parse_errors']:
        print(f'Incomplete comment parsing: {markdown_text(path)}')
    for k,v in result["counts"].items():
        if v: print(f"- {k}: {v}")
    for item in result["findings"]:
        print(f"\n## {item['code']} - {markdown_text(item['file'])}:{item['line']}\n{item['tag']}: {markdown_text(item['excerpt'])}")

def emit_report(result, format):
    if sys.stdout is None:
        return False
    try:
        if format == 'json':
            print(json.dumps(result, indent=2))
        else:
            print_markdown(result)
        sys.stdout.flush()
        return True
    except (OSError, UnicodeError, ValueError):
        try:
            print('Report output failed; do not treat this run as complete.', file=sys.stderr)
        except (OSError, UnicodeError, ValueError):
            pass
        return False

def main():
    ap=argparse.ArgumentParser(description="Read-only tech debt comment inventory.")
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--format", choices=["markdown","json"], default="markdown")
    args=ap.parse_args(); result=scan(args.paths)
    if not emit_report(result, args.format): return 2
    return 0 if result['coverage_complete'] else 2
if __name__=="__main__": sys.exit(main())
