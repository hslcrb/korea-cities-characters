// SPDX-License-Identifier: MIT
import { readFileSync, writeFileSync, renameSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
export function generate(source) {
  const sections = source.replace(/\r\n/g,'\n').split(/^## /m);
  const langs = ['ko','en','ja'];
  if (sections.length !== 5 || sections.slice(1).map(s=>s.split('\n')[0]).join(',') !== 'ko,en,ja,Evidence') throw Error('invalid section order');
  const evidence = sections[4].trim().split('\n').slice(1).filter(Boolean);
  const urlPattern = /^E\d+ https:\/\/github\.com\/hslcrb\/korea-cities-characters\/(?:(?:tree|commit)\/[a-f0-9]{40}|blob\/[a-f0-9]{40}\/[\w./-]+)$/;
  if (!evidence.length || evidence.some(s=>!urlPattern.test(s)||s.split('/').some(part=>part==='..'||part==='.'))) throw Error('invalid evidence');
  const ids = evidence.map(s=>s.split(' ')[0]);
  if (new Set(ids).size !== ids.length) throw Error('duplicate evidence');
  const refsIn = s=>[...s.matchAll(/\[(E\d+)\]/g)].map(m=>m[1]);
  const digits = s=>[...s.matchAll(/\d+(?:[.,]\d+)*/g)].map(m=>m[0]).sort();
  const data = langs.map((lang,i)=>{
    const lines=sections[i+1].trim().split('\n').slice(1).filter(Boolean);
    if (!lines.length || lines.some(s=>/[<>]/.test(s))) throw Error('invalid paragraph');
    const refs=lines.flatMap(refsIn);
    if(ids.some(id=>!refs.includes(id)) || refs.some(id=>!ids.includes(id))) throw Error('evidence parity');
    return {lang,lines};
  });
  for(const {lines} of data.slice(1)){
    if(lines.length!==data[0].lines.length) throw Error('paragraph parity');
    lines.forEach((line,i)=>{
      if(JSON.stringify(refsIn(line))!==JSON.stringify(refsIn(data[0].lines[i]))||JSON.stringify(digits(line))!==JSON.stringify(digits(data[0].lines[i]))) throw Error('paragraph parity');
    });
  }
  const refs=evidence.map(s=>{const [id,url]=s.split(' ');return {id,url};});
  return '// Generated from docs/integrated-history.md; do not edit.\n'+
    'const sections = '+JSON.stringify(data)+';\n'+
    'const evidence = '+JSON.stringify(refs)+';\n'+
    'const escape = (s:unknown) => String(s).replace(/[&<>"\\x27]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","\\x27":"&#39;"}[c] ?? c));\n'+
    'type Child = string | number | null | {html:string} | Child[];\n'+
    'function renderChild(c:Child):string {return Array.isArray(c)?c.map(renderChild).join(""):c===null?"":typeof c==="object"?c.html:escape(c);}\n'+
    'function h(tag:string,attrs:Record<string,string>|null,...children:Child[]){const a=Object.entries(attrs??{}).map(([k,v])=>" "+k+"=\\""+escape(v)+"\\"").join("");return {html:"<"+tag+a+">"+children.map(renderChild).join("")+"</"+tag+">"};}\n'+
    'const titles:Record<string,string> = {ko:"한국어",en:"English",ja:"日本語"};\n'+
    'export default function History(){return <div class="history-body">{sections.map(({lang,lines})=><section lang={lang}><h2>{titles[lang]}</h2>{lines.map(line=><p>{line}</p>)}</section>)}<section lang="en"><h2>Evidence</h2><ul>{evidence.map(({id,url})=><li><a href={url}>{id} — {url.split("/").slice(-1)[0]}</a></li>)}</ul></section></div>}\n';
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const input=new URL('../../docs/integrated-history.md',import.meta.url);
  const output=new URL('./history.generated.tsx',import.meta.url);
  const temp=new URL('./history.generated.tsx.tmp',import.meta.url);
  const result=generate(readFileSync(input,'utf8'));
  writeFileSync(temp,result);renameSync(temp,output);
}
