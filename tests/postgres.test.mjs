import {readFileSync as read} from 'node:fs'
import {PGlite} from '@electric-sql/pglite'
import {Kafka} from 'kafkajs'
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
const {expected,events,report}=JSON.parse(read(new URL('../data/fixture.json', import.meta.url)))
const packets=events.map(([unit,received,result],id)=>({key:String(unit),value:JSON.stringify({id,unit,received,result})}))
const records=new Map()
function ingest(message){
  const {id,unit,received,result}=JSON.parse(message.value.toString())
  assert.equal(String(unit),message.key.toString())
  assert.deepEqual([unit,received,result],events[id])
  records.set(id,[unit,received,result])
}
if(process.argv.includes('--kafka')){
 const broker=process.env.KAFKA_BROKER
 if(!broker) throw Error('Set KAFKA_BROKER to a disposable local test broker')
 const kafka=new Kafka({clientId:'station-audit',brokers:[broker]})
 const topic='station-'+randomUUID(),admin=kafka.admin(),p=kafka.producer(),c=kafka.consumer({groupId:topic})
 let timer
 try{
  await admin.connect()
  await admin.createTopics({topics:[{topic,numPartitions:1,replicationFactor:1}]})
  console.log('Test topic:',topic)
  await p.connect()
  for(let i=0;i<packets.length;i+=500)await p.send({topic,messages:packets.slice(i,i+500)})
  await c.connect();await c.subscribe({topic,fromBeginning:true})
  await new Promise((resolve,reject)=>{
   timer=setTimeout(()=>reject(Error('Incomplete event stream')),60000)
   c.run({eachMessage:async({message})=>{ingest(message);if(records.size===events.length)resolve()}}).catch(reject)
  })
 }finally{clearTimeout(timer);await Promise.allSettled([c.disconnect(),p.disconnect(),admin.disconnect()])}
}else{packets.forEach(ingest);ingest(packets[0])}
assert.equal(records.size,events.length)
const db=new PGlite()
await db.exec(read(new URL('../sql/postgres_audit.sql', import.meta.url), 'utf8'))
for(const [target,data,cast] of [['expected(unit,line,shift)',expected,'text'],['events(unit,received,result)',Array.from(records.values()),'timestamp']]){
 await db.query('insert into '+target+' select (v->>0)::int,(v->>1)::'+cast+',v->>2 from jsonb_array_elements($1::jsonb) as t(v)',[JSON.stringify(data)])
}
const actual=await db.query('select * from report order by line,shift')
assert.deepEqual(actual.rows.map(r=>Object.values(r).map((v,i)=>i<2?v:Number(v))),report)
console.log(records.size,'events. All six PostgreSQL groups match SQLite.')
await db.close()
