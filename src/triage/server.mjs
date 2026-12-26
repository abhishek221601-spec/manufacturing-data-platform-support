import {McpServer} from '@modelcontextprotocol/sdk/server/mcp.js'
import {StdioServerTransport} from '@modelcontextprotocol/sdk/server/stdio.js'
import {readFileSync} from 'node:fs'
import {z} from 'zod'
const csv=readFileSync(new URL('../../data/incident_register.csv',import.meta.url),'utf8').trim().split(/\r?\n/).slice(1)
const tokens=s=>s.toLowerCase().match(/[a-z]+/g)||[]
const training=[
 'missing absent dropped gap incomplete lost report absent missing delivery ingestion missing rows short count',
 'duplicate repeated twice extra duplicate resend retry replay repeated multiple double duplicate events',
 'blank null result empty invalid measurement reading field null empty value blank result'
].map(tokens)
const vocabulary=new Set(training.flat())
function classify(text){
 const words=tokens(text).filter(w=>vocabulary.has(w))
 const scores=training.map((data,i)=>[i,words.reduce((s,w)=>s+Math.log((1+data.filter(t=>t===w).length)/(data.length+vocabulary.size)),0)]).sort((a,b)=>b[1]-a[1])
 if(scores[0][1]-scores[1][1]<0.4)return 'Needs review. Request the unit ID, line, shift and observed symptom.'
 const [id,issue,owner,before,after,state,action]=csv[scores[0][0]].split(',')
 return JSON.stringify({id,issue,owner,before,after,state,action,review:'Confirm evidence before acting.'})
}
const server=new McpServer({name:'station-triage',version:'1.0.0'})
server.registerTool('triage',{description:'Classify a simulated manufacturing ticket and retrieve incident evidence. Read only.',inputSchema:{symptom:z.string().min(1).max(500)}},async({symptom})=>({content:[{type:'text',text:classify(symptom)}]}))
await server.connect(new StdioServerTransport())
