import {Client} from '@modelcontextprotocol/sdk/client/index.js'
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js'
import {fileURLToPath} from 'node:url'
const symptom=process.argv.slice(2).join(' ').trim()
if(!symptom)throw Error('Provide a short simulated ticket as an argument.')
const client=new Client({name:'shift-assistant',version:'1.0.0'})
await client.connect(new StdioClientTransport({command:process.execPath,args:[fileURLToPath(new URL('./server.mjs',import.meta.url))]}))
try{
 const result=await client.callTool({name:'triage',arguments:{symptom}})
 const text=result.content[0].text
 if(text.startsWith('{')){
  const ticket=JSON.parse(text)
  console.log(ticket.id,ticket.issue,'|',ticket.state)
  console.log('Affected units:',ticket.before,'before and',ticket.after,'after recovery.')
  console.log('Suggested owner:',ticket.owner)
  console.log('Suggested action:',ticket.action)
  console.log(ticket.review)
 }else console.log(text)
}finally{await client.close()}
