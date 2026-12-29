"""Render a local, self-contained client report from a JSON object."""
import json, sys, re
from html import escape
from pathlib import Path
from datetime import date

def render(d):
    def e(s):
        if not isinstance(s,str): raise ValueError('Expected text')
        return escape(s)
    content=[]
    def section(k,t,inner):
        content.append(f'<section><div class="n">{len(content)+1:02}　/　{k}</div><h2>{e(t)}</h2>{inner}</section>')
    if d.get('facts'):
        inner='<p>'+e(d['facts'])+'</p>'
        if d.get('flow'):
            inner+='<ol class="route">'+''.join(f'<li class="{"focus" if i==d.get("focus") else ""}"><b>{e(a)}</b><span>{e(b)}</span></li>' for i,(a,b) in enumerate(d['flow']))+'</ol>'
        if d.get('contrast'):
            inner+='<div class="case">'+''.join(f'<div><small>{e(k)}</small><h3>{e(a)}</h3><p>{e(b)}</p></div>' for k,a,b in d['contrast'])+'</div>'
        section('已确认',d.get('headline','已知的工作情况'),inner)
    if d.get('ideas'):
        section('建议 · 待验证',d.get('proposal','可以先试的做法'),'<div class="grid">'+''.join(f'<article><i>0{i} / {e(k)}</i><h3>{e(a)}</h3><p>{e(b)}</p></article>' for i,(k,a,b) in enumerate(d['ideas'],1))+'</div>')
    checks=d.get('checks',[])
    if checks:
        section('行动清单',d.get('action','下一步验证'),f'<div class="list"><small id="count" aria-live="polite">0 / {len(checks)} 已完成</small><progress max="{len(checks)}" value="0"></progress>'+''.join(f'<label><input type="checkbox">{e(x)}</label>' for x in checks)+'<p class="note">勾选仅用于记录进度，刷新后重置。可打印保留。</p></div>')
    if d.get('tests'):
        section('验证方法','如何判断是否值得继续',''.join(f'<details open><summary>{e(k)}</summary><p>{e(v)}</p></details>' for k,v in d['tests']))
    if d.get('limits'):
        content.append('<aside><b>判断边界　</b>'+e(d['limits'])+'</aside>')
    tags=d.get('tags',['已有信息','待验证','下一步'])
    if len(tags)!=3 or any(len(x)>7 for x in tags): raise ValueError('Use three short labels')
    nodes=''.join(f'<g transform="translate({x} {y})"><rect x="-73" y="-23" width="146" height="46" rx="23" fill="#144848" stroke="#7fb6a8"/><text fill="white" font-size="16" text-anchor="middle" y="6">{e(t)}</text></g>' for t,(x,y) in zip(tags,[(200,46),(85,208),(315,208)]))
    values=dict(title=e(d['title']),lead=e(d['lead']),date=e(d.get('date',date.today().isoformat())),status='阶段诊断' if d.get('partial',True) else '工作诊断',nodes=nodes,content=''.join(content))
    template=(Path(__file__).resolve().parents[1]/'assets/report.html').read_text(encoding='utf8')
    return re.sub('@@([a-z]+)@@',lambda m:values[m[1]],template)
if __name__=='__main__':
    src,dest=sys.argv[1:]
    with open(dest,'x',encoding='utf8') as f: f.write(render(json.loads(Path(src).read_text(encoding='utf8'))))
