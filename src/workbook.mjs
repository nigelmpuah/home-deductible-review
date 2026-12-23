import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
const root=process.argv[2], out=process.argv[3]
if(!root||!out) throw Error('Usage: node src/workbook.mjs study_directory new_output_directory')
await fs.mkdir(out,{recursive:false})
const read=async name=>{let [h,...rows]=(await fs.readFile(root+'/'+name+'.csv','utf8')).trim().split(/\r?\n/);return rows.map(r=>Object.fromEntries(r.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])))}
const policy=await read('policy_results'), opt=await read('options'), sen=await read('sensitivity')
const a=Object.fromEntries([...(await read('assumptions')),...(await read('portfolio'))].map(o=>[o.parameter,o.value]))
const wb=Workbook.create({defaultFont:'Helvetica Neue'})
const money='"$"#,##0.00;("$"#,##0.00);"-"', pct='0.00%;(0.00%);0.00%', count='#,##0'
const sheets=[], chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
function val(s,r,v){s.getRange(r).values=[[v]]}
function put(s,r,vs){s.getRangeByIndexes(r-1,1,1,vs.length).values=[vs]}
function form(s,r,fs,c=1){s.getRangeByIndexes(r-1,c,1,fs.length).formulas=[fs.map(f=>'='+f)]}
function fmt(s,r,f){s.getRange(r).setNumberFormat(f)}
function band(s,r,title){
 let range=s.getRange('B'+r+':'+s.last+r)
 range.format.fill='#E4EEF3';range.format.font={bold:true,color:'#233B50',size:10}
 val(s,'B'+r,title);val(s,'A'+r,'x');s.getRange('A'+r).format.font.color='#C0CDD5'
}
function head(s,r,labels){
 put(s,r,labels);let b=s.getRangeByIndexes(r-1,1,1,labels.length)
 b.format.fill='#F2F2F2';b.format.horizontalAlignment='center';b.format.font={bold:true,size:10,color:'#233B50'}
}
function sheet(name,title,widths,max){
 const s=wb.worksheets.add(name);s.last=chars[widths.length];sheets.push(s)
 s.showGridLines=false
 const rg=s.getRange('B2:'+s.last+Math.min(max,70))
 rg.format.font={name:'Helvetica Neue',size:10,color:'#172E43'};rg.format.rowHeight=14
 s.getRange('A1').format.columnWidth=2.83203125
 widths.forEach((v,i)=>s.getRange(chars[i+1]+'1').format.columnWidth=v)
 val(s,'B2',title);val(s,'B3',name);let line=s.getRange('B2:'+s.last+'2')
 line.format.font={size:14,bold:true,color:'#233B50'}
 line.format.rowHeight=24;line.format.borders={bottom:{style:'thin',color:'#99B8C6'}}
 s.getRange('B3').format.font.color='#336B87'
 return s
}
const S=sheet('Summary','Home insurance profitability by deductible',[21,16,14,17,18,17,17,16,16],38)
const C=sheet('Customer','Household costs and emergency savings',[21,15,15,15,16,16,17,16,17],38)
const T=sheet('Sensitivities','Margins across 100 simulated books per scenario',[21,16,14,15,15,16,16,16,16],44)
const I=sheet('Inputs','Annual pricing assumptions and simulation settings',[28,19,23,20,22,19],29)
const P=sheet('PolicyResults','Annual claims by household and contract',[18,16,17,13,17,17,17,18],30005)
const d=[a.deductible_low,a.deductible_middle,a.deductible_high]
const groups=['Standard','Elevated']
const items=d.flatMap(x=>groups.map(g=>opt.find(o=>o.deductible===x&&o.group===g)))
const num=(s,r)=>{s.getRange(r).format.horizontalAlignment='right'}
const note=(s,r,v)=>{val(s,'B'+r,v);s.getRange('B'+r).format.font={italic:true,size:10,color:'#405968'}}
band(I,5,'Pricing inputs used by Summary and Customer')
head(I,6,['Risk group','Base price','Claim frequency','Mean severity'])
put(I,7,['Standard',a.price_s,a.freq_s,a.sev_s]);put(I,8,['Elevated',a.price_e,a.freq_e,a.sev_e])
head(I,10,['Deductible','Discount']);d.forEach((x,i)=>put(I,i+11,[x,[a.discount_low,a.discount_middle,a.discount_high][i]]))
put(I,15,['Fixed cost per policy',a.fixed]);put(I,16,['Variable cost rate',a.variable]);put(I,17,['Target margin',a.target])
fmt(I,'C7:C8',money);fmt(I,'E7:E8',money);fmt(I,'D7:D8',pct);fmt(I,'B11:B13',money);fmt(I,'C11:C13',pct);fmt(I,'C15',money);fmt(I,'C16:C17',pct)
for (let r of ['C7:C8','C11:C13','C15:C17']){I.getRange(r).format.fill='#FFF2CA';I.getRange(r).format.font.color='#0000FF'}
val(I,'E15','Input check')
form(I,15,['IF(COUNT(C7:C8,C11:C13,C15:C17)<>8,"Missing",IF(OR(MIN(C7:C8)<=0,MIN(C11:C13,C15:C17)<0,MAX(C11:C13)>=1,C16+C17>=1),"Invalid","Complete"))'],5)
band(I,19,'Fixed simulation settings from portfolio.csv and assumptions.csv')
;[['Policies per book',a.policies,'   Base seed',a.seed],['Elevated share',a.share,'   Stress share',a.mix],['Severity multiplier',a.shock,'   Log SD',a.sigma],['Claim cap',a.payment_cap,'   Seeds',a.runs],['Savings threshold',a.reserve,'   Higher threshold',a.large]].forEach((v,i)=>put(I,20+i,v))
fmt(I,'C21',pct);fmt(I,'E21',pct);fmt(I,'C23:C24',money);fmt(I,'E24',money)
note(I,26,'Edit only base prices, discounts and expenses or the target. Rebuild the study to change the loss draws or contract terms.')
note(I,27,'Each loss has a separate deductible and a $100,000 insurer payment cap. All data are synthetic.')
head(P,5,['Household','Risk group','Deductible','Claims','Gross loss','Paid','Retained','Before cap'])
for(let i=0;i<policy.length;i+=3000)P.getRangeByIndexes(i+5,1,3000,8).values=policy.slice(i,i+3000).map(r=>Object.values(r).slice(0,8))
const tab=P.tables.add('B5:I30005',true,'AnnualClaims');tab.showFilterButton=true
P.freezePanes.freezeRows(5);fmt(P,'D6:D30005',money);fmt(P,'F6:I30005',money)
P.getRange('B6:I30005').format.font.size=10
const range=x=>'PolicyResults!$'+x+'$6:$'+x+'$30005'
band(S,5,'Seed 42   /   Underwriting results in USD')
head(S,6,['Risk group','Deductible','Policies','Premium','Paid losses','Expenses','Profit','Loss ratio','Margin'])
head(S,16,['Risk group','Deductible','Price','Required price','Price gap','Combined ratio','Mean paid','Loss removed','Target'])
band(S,15,'Pricing adequacy   /   Positive gaps mean the offered premium exceeds the required price')
band(C,5,'Seed 42   /   Annual premium plus retained losses in USD')
head(C,6,['Risk group','Deductible','Premium','Mean retained','Mean cost','95th pct. cost','Over $1,000','Over $5,000','Claimants'])
band(C,15,'Households with a claim   /   Conditional costs and retention')
head(C,16,['Risk group','Deductible','Premium','Mean retained','Mean cost','95th pct. cost','Over $1,000','Over $5,000','Claimants'])
for(let i=0;i<6;i++){
 const r=7+i,k=r+10,t=11+Math.floor(i/2),o=items[i]
 const filter=range('C')+',$B'+r+','+range('D')+',$C'+r
 const agg=x=>'SUMIFS('+range(x)+','+filter+')'
 val(S,'B'+r,o.group)
 form(S,r,['Inputs!B'+t,'COUNTIFS('+filter+')','D'+r+'*D'+k,agg('G'),'D'+r+'*Inputs!$C$15+E'+r+'*Inputs!$C$16','E'+r+'-F'+r+'-G'+r,'IFERROR(F'+r+'/E'+r+',"n.a.")','IFERROR(H'+r+'/E'+r+',"n.a.")'],2)
 form(S,k,['B'+r,'C'+r,'ROUND(Inputs!$C$'+(7+i%2)+'*(1-Inputs!$C$'+t+'),2)','IFERROR((H'+k+'+Inputs!$C$15)/(1-Inputs!$C$16-Inputs!$C$17),"n.a.")','IFERROR(D'+k+'-E'+k+',"n.a.")','IFERROR((F'+r+'+G'+r+')/E'+r+',"n.a.")','IFERROR(F'+r+'/D'+r+',"n.a.")','IFERROR(1-'+agg('I')+'/'+agg('F')+',"n.a.")','IF(Inputs!$F$15<>"Complete","Check inputs",IF(J'+r+'>=Inputs!$C$17,"Meets","Below"))'])
 for(let j=0;j<2;j++){
 let n=r+10*j,tag=j?'claimant_':''
 form(C,n,['Summary!B'+r,'Summary!C'+r,'Summary!D'+k,'IFERROR(SUMIFS('+range('H')+','+filter+')/'+(j?'J'+r:'Summary!D'+r)+',"n.a.")','D'+n+'+E'+n,'D'+n+'+C'+(27+i+6*j)])
 put2(C,n,7,[o[tag+'over_reserve'],o[tag+'over_large'],o.claimant_count])
 put(C,27+i+6*j,[o.group+' '+o.deductible,o[tag+'p95_cost']-o.offered])
 }
}
function put2(s,r,c,vs){s.getRangeByIndexes(r-1,c,1,vs.length).values=[vs]}
for(let i=0;i<3;i++){
 let r=26+i,m=7+i*2
 form(S,r,['C'+m,...['D','E','F','G','H'].map(col=>'SUM('+col+m+':'+col+(m+1)+')'),'IFERROR(E'+r+'/D'+r+',"n.a.")','IFERROR(G'+r+'/D'+r+',"n.a.")','IFERROR((E'+r+'+F'+r+')/D'+r+',"n.a.")'])
}
band(S,24,'Portfolio totals by contract   /   The same households appear under each alternative')
head(S,25,['Deductible','Policies','Premium','Paid losses','Expenses','Profit','Loss ratio','Margin','Combined'])
note(S,30,'Change a discount on Inputs to reprice the same losses. Loss removed measures the share eliminated by the deductible before the cap.')
note(S,31,'The Sensitivities sheet uses the original published prices. All values come from a synthetic experiment.')
fmt(S,'C7:C12',money);fmt(S,'D7:D12',count);fmt(S,'E7:H12',money);fmt(S,'I7:J12',pct)
fmt(S,'C17:F22',money);fmt(S,'G17:G22',pct);fmt(S,'H17:H22',money);fmt(S,'I17:I22',pct)
fmt(S,'B26:B28',money);fmt(S,'C26:C28',count);fmt(S,'D26:G28',money);fmt(S,'H26:J28',pct);num(S,'J17:J22')
band(C,25,'Seed 42   /   95th percentile of retained loss from options.csv')
note(C,26,'Rows 27–32 include all households. Rows 33–38 include only households with a claim. Savings comparisons exclude premiums.')
fmt(C,'C27:C38',money)
for(let r of [7,17]){fmt(C,'C'+r+':G'+(r+5),money);fmt(C,'H'+r+':I'+(r+5),pct);fmt(C,'J'+r+':J'+(r+5),count)}
band(T,5,'Fixed simulation results at original prices   /   Mean margin and 5th to 95th percentile by book')
head(T,6,['Scenario','Risk group','Deductible','Margin','5th pct.','95th pct.','Below target','Required price','Price offered'])
T.getRange('B7:J33').values=sen.map(o=>[o.scenario,o.group,o.deductible,o.margin,o.margin_p05,o.margin_p95,o.share_below_target,o.required,o.offered])
fmt(T,'D7:D33',money);fmt(T,'E7:H33',pct);fmt(T,'I7:J33',money)
note(T,35,'Each block uses seeds 42–141. Below target shows the share of years with a margin under 5%. Refresh by rerunning the simulation.')
note(T,36,'Severity increases every original loss by 20%. The mix scenario regenerates claims at a 45% elevated probability.')
T.freezePanes.freezeRows(6)
for(let s of [S,C,T,I])s.getRange('B5:'+s.last+'38').format.rowHeight=14
console.log('populated')
wb.recalculate()
const check=()=>S.getRange('D27').values[0][0]
let baseline=check()
console.log('summary',JSON.stringify(S.getRange('B26:J28').values))
console.log('customer',JSON.stringify(C.getRange('B7:J8').values))
val(I,'C12',.10);wb.recalculate();console.log('edit',baseline,check())
if(!(check()<baseline))throw Error('edit test')
val(I,'C12',null);wb.recalculate();console.log('blank',I.getRange('F15').values)
val(I,'C12',0);wb.recalculate();console.log('zero',check())
val(I,'C12',a.discount_middle);wb.recalculate()
if(check()!==baseline)throw Error('restore')
console.log((await wb.inspect({kind:'table',range:'Summary!B26:J28',include:'values,formulas',tableMaxRows:3,tableMaxCols:9,maxChars:450})).ndjson)
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME[?]|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:5}})).ndjson)
await fs.mkdir(out,{recursive:true})
await (await SpreadsheetFile.exportXlsx(wb)).save(out+'/Home_Deductibles.xlsx')
for(let s of sheets){
 const blob=await wb.render({sheetName:s.name,range:'A1:'+s.last+(s===P?11:s===I?28:38),scale:.82,format:'png'})
 await fs.writeFile(out+'/'+s.name+'.png',new Uint8Array(await blob.arrayBuffer()))
}
