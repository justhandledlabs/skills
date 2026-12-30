#!/usr/bin/env python3
from __future__ import annotations
import argparse
import csv
import io
import re
import sys
import string
import os
import stat
import tempfile
from pathlib import Path

def split_row(line):
    if line.startswith(('    ', '\t')):
        return None
    stripped=line.strip(' \t\r\n')
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    if len(stripped)>1 and stripped[-2]=='\\':
        return None
    # Remove exactly the outer delimiters; extra pipes represent empty cells.
    cells=[]; start=1
    for index in range(1,len(stripped)-1):
        char=stripped[index]
        if char == "|" and stripped[index-1] != "\\":
            cells.append(stripped[start:index].strip(' \t')); start=index+1
    cells.append(stripped[start:-1].strip(' \t'))
    return cells

def is_separator(cells):
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)

def alignment(cell):
    c=cell.replace(" ","")
    return (c.startswith(":"), c.endswith(":"))

def sep_for(width, align):
    left,right=align
    return (":" if left else "")+"-"*max(3,width-int(left)-int(right))+(":" if right else "")

def render_table(rows):
    if len(rows)<2 or not is_separator(rows[1]): return None
    cols=len(rows[0])
    if any(len(row)!=cols for row in rows): return None
    aligns=[alignment(c) for c in rows[1]]
    widths=[max(len(rows[r][c]) for r in range(len(rows)) if r!=1) for c in range(cols)]
    out=[]
    for idx,row in enumerate(rows):
        vals=[]
        for c,cell in enumerate(row):
            if idx==1: vals.append(sep_for(widths[c], aligns[c]))
            elif aligns[c][1] and not aligns[c][0]: vals.append(cell.rjust(widths[c]))
            else: vals.append(cell.ljust(widths[c]))
        out.append("| " + " | ".join(vals) + " |")
    return out

def html_block_end(line):
    """Conservative block guard, not an HTML parser."""
    trimmed=line.lstrip(' ')
    if len(line)-len(trimmed)>3:return None
    raw=re.match(r'<(script|pre|style|textarea)(?:[\s>]|$)',trimmed,re.I)
    if raw:return re.compile(r'</'+raw[1]+r'\s*>',re.I)
    for start,end in [('<!--','-->'),('<?','?>'),('<![CDATA[',']]>')]:
        if trimmed.startswith(start):return re.compile(re.escape(end))
    if re.match(r'<![A-Z]',trimmed):return re.compile('>')
    if re.match(r'</?[A-Za-z][A-Za-z0-9-]*(?:[\s/>]|$)',trimmed):return 'blank'
    return None

def format_markdown(text):
    lines=re.findall(r'[^\r\n]*(?:\r\n|\r|\n|$)', text)
    if lines and lines[-1]=='':lines.pop()
    out=[]; i=0; fence=None; html=None; container=False; blank=False
    while i<len(lines):
        line=lines[i]
        if html is not None:
            out.append(line)
            if (html=='blank' and not line.strip()) or (html!='blank' and html.search(line)):
                html=None
            i+=1;continue
        marker=re.match(r'^ {0,3}(`{3,}|~{3,})(.*?)(?:\r?\n|\r)?$',line)
        starts_container=re.match(r'^ {0,3}(?:[-+*]|\d{1,9}[.)])(?:[ \t]|$)|^ {0,3}>',line)
        if not fence and (container or starts_container) and re.search(r'`{3,}|~{3,}',line):
            # Container-relative fences cannot safely be tracked by raw column
            # indentation. Once ambiguous, never guess where formatting resumes.
            # Preserve the complete suffix, including all later code blocks.
            out.extend(lines[i:])
            break
        if fence:
            out.append(line)
            if marker and marker[1][0]==fence[0] and len(marker[1])>=fence[1] and not marker[2].strip():
                fence=None
            i+=1;continue
        if marker and (marker[1][0]!='`' or '`' not in marker[2]):
            fence=(marker[1][0],len(marker[1]),len(line)-len(line.lstrip(' ')));out.append(line);i+=1;continue
        # Do not rewrite nested/list or lazy-continuation content. Resume only
        # at an unindented block after a blank line, not by guessing nesting.
        if starts_container:
            container=True
        elif container and blank and line.strip() and not line.startswith((' ', '\t')):
            container=False
        if container:
            blank=not line.strip()
            out.append(line);i+=1;continue
        blank=not line.strip()
        html=html_block_end(line)
        if html is not None:
            out.append(line)
            if html!='blank' and html.search(line):html=None
            i+=1;continue
        row=split_row(lines[i])
        if row is None:
            out.append(lines[i]); i+=1; continue
        block=[]; j=i
        while j<len(lines) and split_row(lines[j]) is not None:
            block.append(split_row(lines[j])); j+=1
        rendered=render_table(block)
        if rendered:
            for original,replacement in zip(lines[i:j],rendered):
                ending='\r\n' if original.endswith('\r\n') else '\n' if original.endswith('\n') else '\r' if original.endswith('\r') else ''
                indent=re.match(r'^ *',original)[0]
                out.append(indent+replacement+ending)
        else: out.extend(lines[i:j])
        i=j
    return "".join(out)

def csv_cell(value):
    # CSV fields are literal text, not user-authored Markdown or HTML.
    value=value.replace('\r\n','\n').replace('\r','\n')
    return ''.join('<br>' if c=='\n' else '\\|' if c=='|' else f'&#{ord(c)};' if c in string.punctuation or c in ' \t' else c for c in value)

def csv_to_table(text):
    text=text.removeprefix('\ufeff')
    dialect=csv.Sniffer().sniff(text, delimiters=",\t")
    rows=list(csv.reader(io.StringIO(text,newline=''), dialect,strict=True))
    if len(rows)<2: raise ValueError('CSV requires a header and at least one data row')
    if any(len(row)!=len(rows[0]) for row in rows):
        raise ValueError('CSV rows have different column counts; no output written')
    sep=["---" for _ in rows[0]]
    # CSV parsing already established cell boundaries; never split it again.
    escaped=[[csv_cell(cell) for cell in row] for row in rows]
    return "\n".join(render_table([escaped[0],sep]+escaped[1:]))+"\n"

def checked_file(path):
    path=Path(os.path.abspath(path))
    for item in [path,*path.parents]:
        link_info=item.lstat()
        if item.is_symlink() or (getattr(link_info,'st_file_attributes',0) & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400)):
            raise ValueError('linked file paths are not supported')
    info=path.stat()
    if not stat.S_ISREG(info.st_mode): raise ValueError('input must be a regular file')
    return path,info

def replace_checked(path,result,expected):
    path,info=checked_file(path)
    if info.st_nlink>1: raise ValueError('refusing to replace a multiply linked file')
    if not info.st_mode & stat.S_IWUSR: raise ValueError('input is read-only')
    if path.read_bytes()!=expected: raise ValueError('input changed during formatting')
    encoded=result.encode('utf-8')
    if encoded==expected:return
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(prefix='.jhl-format-',suffix='.tmp',dir=path.parent,delete=False) as target:
            temporary=Path(target.name)
            target.write(encoded);target.flush();os.fsync(target.fileno())
        os.chmod(temporary,stat.S_IMODE(info.st_mode))
        checked_file(path)
        if path.read_bytes()!=expected: raise ValueError('input changed before replacement')
        os.replace(temporary,path)
        temporary=None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def main():
    ap=argparse.ArgumentParser(description="Format Markdown tables or convert CSV to Markdown.")
    ap.add_argument("path", nargs="?")
    ap.add_argument("--from-csv", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true")
    args=ap.parse_args()
    try:
        if args.path:
            path,_=checked_file(args.path)
            original=path.read_bytes()
            text=original.decode('utf-8')
        else:
            if hasattr(sys.stdin,'reconfigure'):sys.stdin.reconfigure(newline='')
            text=sys.stdin.read()
        result=csv_to_table(text) if args.from_csv else format_markdown(text)
        if args.write:
            if not args.path: raise ValueError("--write requires a file path")
            if not args.force: raise ValueError("pass --force to write in place")
            replace_checked(path,result,original)
        else:
            if sys.stdout is None:raise ValueError('stdout is unavailable')
            try:
                if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(newline='')
                sys.stdout.write(result)
                sys.stdout.flush()
            except (OSError,UnicodeError,ValueError):
                sys.stdout=None
                raise
    except (OSError,UnicodeError,ValueError,csv.Error) as error:
        print(f'CANNOT_FORMAT: {error}',file=sys.stderr)
        raise SystemExit(2)
if __name__=="__main__": main()
