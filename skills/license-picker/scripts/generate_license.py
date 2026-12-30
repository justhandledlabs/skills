#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import re
import sys
import os
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LICENSE_DIR = ROOT / "references" / "licenses"
ALIASES = {"mit":"mit", "apache":"apache-2.0", "apache-2.0":"apache-2.0", "bsd-3":"bsd-3-clause", "bsd-3-clause":"bsd-3-clause", "bsd-2":"bsd-2-clause", "bsd-2-clause":"bsd-2-clause", "gpl-3.0":"gpl-3.0", "gpl3":"gpl-3.0", "mpl-2.0":"mpl-2.0", "mpl2":"mpl-2.0", "unlicense":"unlicense"}

def supported_ids():
    return sorted(set(ALIASES.values()))

def render(license_id, holder, year):
    for name,value in [('license',license_id),('holder',holder)]:
        if not isinstance(value,str) or not value.strip():
            raise ValueError(f'{name} must be a non-empty string')
    if isinstance(year,bool) or not isinstance(year,(str,int)) or not str(year).strip():
        raise ValueError('year must be a non-empty string or integer')
    key = ALIASES.get(license_id.lower())
    if not key:
        raise ValueError('unsupported license id; supported: '+', '.join(supported_ids()))
    template = (LICENSE_DIR / f"{key}.txt").read_text(encoding="utf-8")
    values={'holder':holder,'year':str(year)}
    return re.sub(r'\{(holder|year)\}',lambda match:values[match[1]],template).rstrip()+'\n'

def unlinked_path(path):
    path=Path(os.path.abspath(path))
    for part in [path,*path.parents]:
        if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()):
            raise ValueError('linked paths are not supported')
    return path

def write_license(path,text,force=False):
    encoded=text.encode('utf-8')
    path=unlinked_path(path)
    if not path.exists():
        # Exclusive creation protects an output that appears after the check.
        with path.open('xb') as output:
            output.write(encoded);output.flush();os.fsync(output.fileno())
        return
    if not force:raise ValueError('target exists; pass --force to overwrite')
    info=path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink>1:
        raise ValueError('output must be a regular, singly linked file')
    if not info.st_mode & stat.S_IWUSR:raise ValueError('output is read-only')
    original=path.read_bytes()
    if original==encoded:return
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(prefix='.jhl-license-',suffix='.tmp',dir=path.parent,delete=False) as output:
            temporary=Path(output.name)
            output.write(encoded);output.flush();os.fsync(output.fileno())
        os.chmod(temporary,stat.S_IMODE(info.st_mode))
        unlinked_path(path)
        if path.read_bytes()!=original:raise ValueError('output changed before replacement')
        os.replace(temporary,path)
        temporary=None
    finally:
        if temporary is not None:temporary.unlink(missing_ok=True)

def main():
    ap=argparse.ArgumentParser(description="Generate a LICENSE file from bundled templates.")
    ap.add_argument("--license", required=False)
    ap.add_argument("--holder", required=False)
    ap.add_argument("--year", required=False)
    ap.add_argument("--input-json")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--output", default="LICENSE")
    args=ap.parse_args()
    try:
        data={}
        if args.input_json:
            data=json.loads(unlinked_path(args.input_json).read_text(encoding="utf-8"))
        if not isinstance(data,dict):raise ValueError('input JSON must be an object')
        choose=lambda name:getattr(args,name) if getattr(args,name) is not None else data.get(name)
        text=render(choose('license'),choose('holder'),choose('year'))
        if args.write:
            write_license(args.output,text,args.force)
        else:
            if sys.stdout is None:raise ValueError('stdout is unavailable')
            try:
                sys.stdout.write(text)
                sys.stdout.flush()
            except (OSError,UnicodeError,ValueError):
                sys.stdout=None
                raise
    except (OSError,UnicodeError,ValueError) as error:
        print(f'CANNOT_GENERATE: {error}',file=sys.stderr)
        raise SystemExit(2)
if __name__=="__main__":
    main()
