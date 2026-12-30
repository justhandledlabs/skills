"""Static comment spans. No scanned source execution or network fetching."""
import importlib
from bisect import bisect_right
import json
import subprocess
import time
from pathlib import Path

LANGUAGES={'.go':'go','.java':'java','.rb':'ruby','.php':'php','.c':'c','.cpp':'cpp','.cs':'c_sharp','.rs':'rust','.md':'markdown'}
PARSE_TIMEOUT_SECONDS=20

def comment_spans(extension,text):
    data=text.encode('utf-8')
    if extension in {'.js','.ts','.jsx','.tsx'}:
        result=subprocess.run(['node',str(Path(__file__).with_name('js_comments.mjs'))],input=json.dumps({'source':text,'extension':extension}),capture_output=True,text=True,encoding='utf-8',timeout=PARSE_TIMEOUT_SECONDS,check=False)
        if result.returncode:raise ValueError('JavaScript comment parsing incomplete')
        spans=json.loads(result.stdout)
    else:
        from tree_sitter import Language,Parser
        name=LANGUAGES[extension]
        def parser(language,inline=False):
            mod=importlib.import_module('tree_sitter_'+language)
            factory=mod.inline_language if inline else mod.language_php if language=='php' else mod.language
            return Parser(Language(factory()))
        spans=[]
        deadline=time.monotonic()+PARSE_TIMEOUT_SECONDS
        def expired(*_):return time.monotonic()>=deadline
        def parse_chunk(chunk,engine,base=0,markdown=False,inline=False):
            if expired():raise TimeoutError('Comment parse deadline exceeded')
            tree=engine.parse(lambda offset,point:chunk[offset:offset+16384],progress_callback=expired)
            if tree is None or expired():raise TimeoutError('Comment parse deadline exceeded')
            if tree.root_node.has_error:raise ValueError('Source syntax incomplete')
            stack=[tree.root_node]
            while stack:
                if expired():raise TimeoutError('Comment traversal deadline exceeded')
                node=stack.pop()
                if node.type in ('comment','line_comment','block_comment'):
                    spans.append((base+node.start_byte,base+node.end_byte));continue
                if markdown and node.type in ('fenced_code_block','indented_code_block','code_span'):continue
                if markdown and node.type=='inline' and not inline:
                    parse_chunk(chunk[node.start_byte:node.end_byte],parser('markdown',True),base+node.start_byte,True,True);continue
                if markdown and node.type in ('html_block','html_tag'):
                    parse_chunk(chunk[node.start_byte:node.end_byte],parser('html'),base+node.start_byte);continue
                stack.extend(reversed(node.children))
        parse_chunk(data,parser(name),markdown=extension=='.md')
    for start,end in sorted(set(tuple(s) for s in spans)):
        if not 0<=start<=end<=len(data):raise ValueError('Invalid parser span')
        yield start,end

def comment_lines(extension,text):
    data=text.encode('utf-8')
    # Materialize first: malformed input must not leak partial findings as complete.
    spans=list(comment_spans(extension,text))
    starts=[0]
    position=0
    for part in text.splitlines(keepends=True):
        position+=len(part.encode('utf-8'))
        starts.append(position)
    for start,end in spans:
        index=bisect_right(starts,start)-1
        line=index+1
        column=len(data[starts[index]:start].decode('utf-8'))
        for offset,part in enumerate(data[start:end].decode('utf-8').splitlines()):
            yield line+offset,column if offset==0 else 0,part,'parsed-comment'
