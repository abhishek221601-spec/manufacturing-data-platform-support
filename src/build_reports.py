"""Generate a portable Power BI project and a browser view from the same report."""
import csv,json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'data/shift_comparison.csv').open()))
def save(path,obj):
    p=root/'reports/powerbi'/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2))
    assert json.loads(p.read_text())==obj
base='https://developer.microsoft.com/json-schemas/fabric/item/'
def schema(name,version):
    return {'$schema':base+name+'/'+version+'/schema.json'}
save('Audit.pbip',{'version':'1.0','artifacts':[{'report':{'path':'Audit.Report'}}],'settings':{'enableAutoRecovery':True}})
save('Audit.Report/definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../Audit.SemanticModel'}}})
save('Audit.SemanticModel/definition.pbism',{'version':'1.0','settings':{}})
cols=list(rows[0])+['Group']
def literal(row):
    return '{'+','.join([json.dumps(row[k]) if k in cols[:3] else row[k] for k in cols[:-1]]+[json.dumps(row['Line']+' / '+row['Shift'])])+'}'
expr='#table({'+','.join(map(json.dumps,cols))+'}, {'+','.join(map(literal,rows))+'})'
table={'name':'Operations','columns':[{'name':k,'sourceColumn':k,'dataType':'string' if k in cols[:3]+['Group'] else 'double' if k=='Rate' else 'int64'} for k in cols],
'partitions':[{'name':'Operations','mode':'import','source':{'type':'m','expression':expr}}],
'measures':[{'name':k,'expression':'SUM(Operations['+col+'])','formatString':'#,0'} for k,col in [('Affected units','Exceptions'),('Missing events','Missing'),('Duplicate IDs','Duplicates'),('Blank results','Blanks')]]}
save('Audit.SemanticModel/model.bim',{'name':'Audit','compatibilityLevel':1600,'model':{'culture':'en-US','tables':[table]}})
def report(path,v,body):
    name=path.split('/')[-1]
    save('Audit.Report/definition/'+path+'.json',{**schema('report/definition/'+('visualContainer' if name=='visual' else 'pagesMetadata' if name=='pages' else 'versionMetadata' if name=='version' else name),v),**body})
page='a8f12ab1b2123d660001'
report('version','1.0.0',{'version':'2.0.0'})
report('report','2.0.0',{'themeCollection':{'baseTheme':{'name':'CY24SU06','reportVersionAtImport':'5.55','type':'SharedResources'}}})
report('pages/pages','1.0.0',{'pageOrder':[page],'activePageName':page})
prefix='pages/'+page+'/'
report(prefix+'page','2.0.0',{'name':page,'displayName':'Manufacturing audit • Before and after replay','displayOption':'FitToPage','height':720,'width':1280})
def projection(key,typ='Column'):
    return {'projections':[{'field':{typ:{'Expression':{'SourceRef':{'Entity':'Operations'}},'Property':key}},'queryRef':'Operations.'+key}]}
for i,measure in enumerate(table['measures']):
    uid=f'{10000000000000000000+i}'
    report(prefix+'visuals/'+uid+'/visual','2.1.0',{'name':uid,'position':{'x':10+i%2*635,'y':10+i//2*355,'z':i,'height':340,'width':620,'tabOrder':i},'visual':{'visualType':'clusteredBarChart','query':{'queryState':{'Category':projection('Group'),'Series':projection('Stage'),'Y':projection(measure['name'],'Measure')}},'drillFilterOtherVisuals':True}})
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Manufacturing audit</title>
<style>
*{box-sizing:border-box}body{background:#edf3f4;color:#152e42;font:16px/1.5 system-ui;margin:4% auto;padding:0 18px;max-width:990px}
header,section{background:white;padding:24px 30px;margin-bottom:14px;border-radius:14px}header{background:#112f46;color:white}
h1{font-size:clamp(23px,4vw,36px);letter-spacing:-1px;margin:4px 0 10px}small{font-weight:bold;letter-spacing:2px;color:#87dece}
h2{font-size:19px;margin:0 0 14px}select{font:inherit;padding:5px;border-radius:6px;margin-right:12px}
#metrics{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}strong{display:block;font-size:28px}
.row{display:grid;grid-template-columns:86px 1fr 65px;gap:12px;margin:14px 0;align-items:center}
b{font-size:14px}i{height:10px;display:block;background:#cf641b;margin:3px 0;border-radius:2px}i+i{background:#00776e}
em{font-style:normal;color:#a34d14}span{color:#00776e}p{margin:8px 0}footer{font-size:14px}
</style><header><small>OPERATIONS   /   SIMULATED DATA</small><h1>Manufacturing test audit</h1>
<p>Replaying missing events restored 200 records. Duplicate IDs and blank results remain open.</p></header>
<section><label>Line <select id="line"><option>All</option><option>A</option><option>B</option><option>C</option></select></label>
<label>Shift <select id="shift"><option>All</option><option>Day</option><option>Night</option></select></label></section>
<section id="metrics" aria-live="polite"></section><section><h2>Share of units with data issues</h2>
<em>Before replay</em> &nbsp; <span>After replay</span><div id="chart"></div><footer>Each bar uses the same 0–12% scale. A recorded test failure counts as valid data.</footer></section>
<section><h2>Open follow-up for this selection</h2><div id="next"></div></section>
<script>const data="""+json.dumps(rows)+""";
const el=id=>document.getElementById(id);
function render(){
 const subset=data.filter(r=>['Line','Shift'].every(k=>['All',r[k]].includes(el(k.toLowerCase()).value)));
 const before=subset.filter(r=>r.Stage==='Before'),after=subset.filter(r=>r.Stage==='After');
 const sum=(a,k)=>a.reduce((s,r)=>s+Number(r[k]),0);
 const stats={'Expected units':sum(before,'Expected'),'Before replay':sum(before,'Exceptions'),'After replay':sum(after,'Exceptions'),'Restored':sum(before,'Missing')-sum(after,'Missing')};
 el('metrics').innerHTML=Object.entries(stats).map(([k,v])=>'<div>'+k+'<strong>'+v.toLocaleString('en-US')+'</strong></div>').join('');
 el('chart').innerHTML=before.map((r,i)=>{const a=100*r.Rate,b=100*after[i].Rate;
 return '<div class="row"><b>'+r.Line+' / '+r.Shift+'</b><div><i style="width:'+a/12*100+'%"></i><i style="width:'+b/12*100+'%"></i></div><b><em>'+a.toFixed(1)+'%</em><br><span>'+b.toFixed(1)+'%</span></b></div>'}).join('');
 el('next').innerHTML='<p>Integration team — check retry keys for '+sum(after,'Duplicates')+' duplicate IDs.</p><p>Station team — verify source readings for '+sum(after,'Blanks')+' blank results.</p>';
}
el('line').onchange=el('shift').onchange=render;render()</script></html>"""
(root/'reports/dashboard.html').write_text(html,encoding='utf8')
