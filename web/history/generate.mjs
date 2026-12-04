// SPDX-License-Identifier: MIT
// Restricted Markdown dialect: headings and plain paragraphs only.
// JSON encoding keeps source text from becoming executable JSX.
import { readFileSync, writeFileSync, renameSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
export function generate(source) {
  const sections = source.replace(/\r\n/g,'\n').split(/^## /m);
  const langs = ['ko','en','ja'];
  if (sections.length !== 5 || sections.slice(1).map(s=>s.split('\n')[0]).join(',') !== 'ko,en,ja,Evidence') throw Error('invalid section order');
  const evidence = sections[4].trim().split('\n').slice(1).filter(Boolean);
  if (!evidence.length || evidence.some(s=>!/^E\d+ https:\/\/github\.com\/hslcrb\/korea-cities-characters\/blob\/[a-f0-9]{40}\/[\w./-]+$/.test(s))) throw Error('invalid evidence');
  const ids = evidence.map(s=>s.split(' ')[0]);
  if (new Set(ids).size !== ids.length) throw Error('duplicate evidence');
  const data = langs.map((lang,i)=>{
    const lines=sections[i+1].trim().split('\n').slice(1).filter(Boolean);
    if (!lines.length || lines.some(s=>/[<>]/.test(s))) throw Error('invalid paragraph');
    const refs=lines.flatMap(s=>[...s.matchAll(/\[(E\d+)\]/g)].map(m=>m[1]));
    if(ids.some(id=>!refs.includes(id)) || refs.some(id=>!ids.includes(id))) throw Error('evidence parity');
    return {lang,lines};
  });
  const refs=evidence.map(s=>{const [id,url]=s.split(' ');return {id,url};});
  return '// Generated from docs/integrated-history.md; do not edit.\n'+
    'const sections = '+JSON.stringify(data)+';\n'+
    'const evidence = '+JSON.stringify(refs)+';\n'+
    'export default function History(){return <main><h1>Korea Cities Characters</h1>{sections.map(({lang,lines})=><section key={lang} lang={lang}><h2>{lang}</h2>{lines.map((line,i)=><p key={i}>{line}</p>)}</section>)}<section><h2>Evidence</h2><ul>{evidence.map(({id,url})=><li key={id}><a href={url}>{id}</a></li>)}</ul></section></main>}\n';
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const input=new URL('../../docs/integrated-history.md',import.meta.url);
  const output=new URL('./history.generated.tsx',import.meta.url);
  const temp=new URL('./history.generated.tsx.tmp',import.meta.url);
  const result=generate(readFileSync(input,'utf8'));
  writeFileSync(temp,result);renameSync(temp,output);
}
