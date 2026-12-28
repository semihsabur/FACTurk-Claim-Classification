const fs=require('fs')
const objects=[]
function add(s){objects.push(s);return objects.length}
add('<< /Type /Catalog /Pages 2 0 R >>')
add('')
const extra='ĞğİıŞş—–’“”−'
const enc=add('<< /Type /Encoding /BaseEncoding /WinAnsiEncoding /Differences [128 /Gbreve /gbreve /Idotaccent /dotlessi /Scedilla /scedilla /emdash /endash /quoteright /quotedblleft /quotedblright /minus] >>')
const hex=n=>n.toString(16).padStart(2,'0')
function stream(s){return '<< /Length '+s.length+' >>\nstream\n'+s+'\nendstream'}
const map=add(stream('/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def /CMapName /TR def /CMapType 2 def 1 begincodespacerange <00> <FF> endcodespacerange 2 beginbfrange <20> <7e> <0020> <a0> <ff> <00a0> endbfrange '+extra.length+' beginbfchar '+[...extra].map((c,i)=>'<'+hex(128+i)+'> <'+hex(c.charCodeAt()).padStart(4,'0')+'>').join(' ')+' endbfchar endcmap CMapName currentdict /CMap defineresource pop end end'))
for(const name of ['Times-Roman','Times-Bold'])add('<< /Type /Font /Subtype /Type1 /BaseFont /'+name+' /Encoding 3 0 R /ToUnicode 4 0 R >>')
function encode(s){return [...s].map(c=>{const n=extra.includes(c)?128+extra.indexOf(c):c.charCodeAt();if(n>255)throw Error(c);return hex(n)}).join('')}
const widths=[250,333,408,500,500,833,778,180,333,333,500,564,250,333,250,278,...Array(10).fill(500),278,278,564,564,564,444,921,722,667,667,722,611,556,722,722,333,389,722,611,889,722,722,556,722,667,556,611,722,722,944,722,722,611,333,278,333,469,500,333,444,500,444,500,444,333,500,500,278,278,500,278,778,500,500,500,500,333,389,278,500,500,722,500,500,444]
function width(s,z){return [...s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('ı','i')].reduce((a,c)=>a+(widths[c.charCodeAt()-32]||600),0)*z/1000}
const pages=[]
let out='',x,y
function line(s,z,b=false,xx=x,yy=y){out+='BT /F'+(b?2:1)+' '+z+' Tf '+xx+' '+(842-yy)+' Td <'+encode(s)+'> Tj ET\n'}
function rule(){out+='0.5 w '+x+' '+(842-y)+' m '+(x+239)+' '+(842-y)+' l S\n'}
const parts=fs.readFileSync('Rapor.html','utf8').split('<main>').slice(1)
for(let p=0;p<parts.length;p++){
 out='';x=58;y=53
 for(const m of parts[p].matchAll(/<(h1|h2|h3|p|tr|div)(?: class="bar")?>(.*?)<\/\1>/g)){
 let [,tag,s]=m
 if(tag==='div'){
 let name=s.split('>')[1].split('<')[0],v=s.split(' ').pop()
 let w=Number(v.replace(',','.'))*2.9
 y+=17
 line(name,10,false,x,y)
 out+='0 g 170 '+(842-y)+' '+w+' 7 re f\n'
 line(v,10,false,177+w,y)
 continue
 }
 if(tag==='tr'){
 const pos=[0,155,230,305,401]
 out+='0.4 w 58 '+(842-y)+' m 537 '+(842-y)+' l S\n'
 Array.from(s.matchAll(/<t[dh]>(.*?)<\/t[dh]>/g)).forEach((a,i)=>line(a[1],11,s.includes('<th>'),x+pos[i],y+14))
 y+=20
 if(s.includes('Toplam')){out+='0.4 w 58 '+(842-y)+' m 537 '+(842-y)+' l S\n';y+=7}
 continue
 }
 let center=tag==='h1'||(!p&&tag==='h3'),bold=tag!=='p'
 let z=tag==='h1'?16:tag==='h2'?13:tag==='h3'||s.startsWith('[')?11:12
 let t=''
 function emit(){
 y+=z*1.37
 line(t,z,bold,center?297-width(t,z)*.52:x,y)
 t=''
 }
 if(tag==='h2')y+=4
 for(let w of s.split(' ')){
 if(width(t+' '+w,z)>(bold?445:474))emit()
 t+=(t?' ':'')+w
 }
 emit();y+=5
 }
 console.log(p+1,y)
 if(y>795)throw Error('overflow')
 line(String(p+1),9,false,295,816)
 const content=add(stream(out))
 pages.push(add('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents '+content+' 0 R >>'))
}
objects[1]='<< /Type /Pages /Count '+pages.length+' /Kids ['+pages.map(i=>i+' 0 R').join(' ')+'] >>'
let pdf='%PDF-1.4\n',xref='xref\n0 '+(objects.length+1)+'\n0000000000 65535 f \n'
objects.forEach((s,i)=>{xref+=String(pdf.length).padStart(10,'0')+' 00000 n \n';pdf+=(i+1)+' 0 obj\n'+s+'\nendobj\n'})
fs.writeFileSync('Rapor.pdf',pdf+xref+'trailer\n<< /Root 1 0 R /Size '+(objects.length+1)+' >>\nstartxref\n'+pdf.length+'\n%%EOF\n')



