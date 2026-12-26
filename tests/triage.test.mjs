import {fileURLToPath} from 'node:url'
import {Client} from '@modelcontextprotocol/sdk/client/index.js'
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js'
import assert from 'node:assert/strict'
const client=new Client({name:'audit-test',version:'1.0.0'})
await client.connect(new StdioClientTransport({command:process.execPath,args:[fileURLToPath(new URL('../src/triage/server.mjs', import.meta.url))]}))
try {
 for(const [symptom,label] of [['200 missing readings','INC-01'],['event received twice','INC-02'],['empty measurement','INC-03'],['unclear issue','Needs review']]){
  const res=await client.callTool({name:'triage',arguments:{symptom}})
  console.log(res.content[0].text)
  assert(res.content[0].text.includes(label))
 }
}finally{await client.close()}
