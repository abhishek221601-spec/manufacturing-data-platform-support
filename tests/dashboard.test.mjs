import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const nodes={line:{value:'All'},shift:{value:'All'},metrics:{},chart:{},next:{}}
vm.runInNewContext(fs.readFileSync(new URL('../reports/dashboard.html', import.meta.url),'utf8').split('<script>')[1].split('</script>')[0],{document:{getElementById:id=>nodes[id]}})
assert(nodes.metrics.innerHTML.includes('368') && nodes.metrics.innerHTML.includes('168'))
nodes.line.value='B';nodes.shift.value='Night';nodes.shift.onchange()
assert(nodes.chart.innerHTML.includes('11.4%') && nodes.chart.innerHTML.includes('1.4%'))
assert(nodes.metrics.innerHTML.includes('228') && nodes.metrics.innerHTML.includes('>28<'))
console.log('Report checks passed')
