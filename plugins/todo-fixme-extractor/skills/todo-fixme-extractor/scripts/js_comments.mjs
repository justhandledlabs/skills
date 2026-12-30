import {parse} from '@babel/parser';
import {readFileSync} from 'node:fs';
try{
  const {source,extension}=JSON.parse(readFileSync(0,'utf8'));
  const plugins=[];
  if(['.ts','.tsx'].includes(extension))plugins.push('typescript');
  if(['.jsx','.tsx'].includes(extension))plugins.push('jsx');
  const ast=parse(source,{sourceType:'unambiguous',plugins,errorRecovery:false});
  let cursor=0,bytes=0;
  const spans=(ast.comments??[]).map(c=>{
    bytes+=Buffer.byteLength(source.slice(cursor,c.start),'utf8');
    const start=bytes;
    bytes+=Buffer.byteLength(source.slice(c.start,c.end),'utf8');
    cursor=c.end;
    return [start,bytes];
  });
  process.stdout.write(JSON.stringify(spans));
}catch{
  process.stderr.write('Comment parser unavailable or input syntax incomplete.');
  process.exitCode=2;
}
