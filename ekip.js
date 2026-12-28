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
const codefont=add('<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding 3 0 R /ToUnicode 4 0 R >>')
let html='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FACTurk | Ekip teknik rehberi</title><style>body{font:17px/1.48 Georgia,serif;color:black;max-width:47em;margin:auto;padding:1em}pre{font:14px/1.5 monospace;overflow:auto;padding:1em;border:1px solid}table{width:100%;border-collapse:collapse}td,th{padding:5px;text-align:left;border-bottom:1px solid}section{break-before:page;margin:3em 0}a{color:black}header{border-bottom:1px solid}h2{font-size:1.32em}h3{font-size:1.08em}@media print{nav{display:none}section{margin:0}body{font-size:10pt}pre{font-size:9pt}}</style>'
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const parts=fs.readFileSync('ekip.txt','utf8').trim().split(/\r?\n---\r?\n/)
html+='<nav><h1>FACTurk / Ekip teknik rehberi</h1>'+parts.map((s,i)=>'<a href="#s'+i+'">'+esc(s.match(/^## (.*)$/m)[1])+'</a><br>').join('')+'</nav>'
for(let p=0;p<parts.length;p++){
 out='';x=49;y=55
 const hr=yy=>out+='0.5 w 49 '+(842-yy)+' m 546 '+(842-yy)+' l S\n'
 line('FACTurk    /    EKİP TEKNİK REHBERİ',9,true,x,35)
 line('21 ARALIK 2026',9,false,475,35)
 hr(43);hr(790)
 line('Yapay Zeka Projesi    /    Deney kaydı ve uygulama kılavuzu',9,false,x,806)
 line((p+1)+'   /   '+parts.length,9,true,513,806)
 html+='<section id="s'+p+'"><header>FACTurk / '+(p+1)+' / '+parts.length+'</header>'
 let mode=''
 function close(){
 if(mode==='>'){hr(y+4);y+=10;html+='</pre>'}
 if(mode==='|'){hr(y+3);y+=10;html+='</table>'}
 mode=''
 }
 for(let t of parts[p].split(/\r?\n/)){
 if(mode&&mode!==t[0])close()
 if(!t)continue
 if(t[0]==='>'){
 if(!mode){html+='<pre>';hr(y+1);y+=5;mode='>'}
 t=t.slice(1);html+=esc(t)+'\n';y+=14
 if(t.length*6>480)throw Error(t)
 out+='BT /F3 10 Tf 56 '+(842-y)+' Td <'+encode(t)+'> Tj ET\n'
 continue
 }
 if(t[0]==='|'){
 const first=!mode
 if(first){html+='<table>';hr(y);mode='|'}
 let tag=first?'th':'td'
 y+=16;html+='<tr>'
 t.slice(1).split('|').forEach((v,i)=>{line(v,10.5,first,[52,185,278,370,463][i],y);html+='<'+tag+'>'+esc(v)+'</'+tag+'>'})
 html+='</tr>';if(first)hr(y+3)
 continue
 }
 const h=t.startsWith('## ')?2:t.startsWith('# ')?1:t.startsWith('+ ')?3:0
 if(h)t=t.replace(/^(##?|\+) /,'')
 const tag=h?'h'+h:'p'
 html+='<'+tag+'>'+(t.startsWith('https://')?'<a href='+JSON.stringify(t)+'>'+esc(t)+'</a>':esc(t))+'</'+tag+'>'
 const z=[12,22,16,13][h]
 if(h)y+=4
 let buf=''
 function flush(){y+=z*1.45;line(buf,z,!!h);buf=''}
 for(const w of t.split(' ')){
 if(width(buf+' '+w,z)>(h?449:491))flush()
 buf+=(buf?' ':'')+w
 }
 flush();y+=8
 }
 close();html+='</section>'
 console.log(p+1,y.toFixed(1))
 if(y>780)throw Error('OVERFLOW')
 const content=add(stream(out))
 pages.push(add('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> /Contents '+content+' 0 R >>'))
}
objects[1]='<< /Type /Pages /Count '+pages.length+' /Kids ['+pages.map(i=>i+' 0 R').join(' ')+'] >>'
let pdf='%PDF-1.4\n',xref='xref\n0 '+(objects.length+1)+'\n0000000000 65535 f \n'
objects.forEach((s,i)=>{xref+=String(pdf.length).padStart(10,'0')+' 00000 n \n';pdf+=(i+1)+' 0 obj\n'+s+'\nendobj\n'})
fs.writeFileSync('Ekip_Rehberi.pdf',pdf+xref+'trailer\n<< /Root 1 0 R /Size '+(objects.length+1)+' >>\nstartxref\n'+pdf.length+'\n%%EOF\n')




fs.writeFileSync('Ekip_Rehberi.html',html+'</html>')

