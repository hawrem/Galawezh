/* Corpus tools for the Gelawêj Corpus: concordance, distribution, collocates, comparison, word list,
   n-grams and keywords. Everything runs in the reader's browser on corpus.json; there is no server.
   Spelling: only the letter-encoding variants in orthography_map.json are treated as equal
   (ك/ک, ي/ى/ی, أآإ/ا, ؤ/و, ة/ە, word-final ه/ە, tatweel, harakat). Variant spellings stay distinct
   words unless the reader ticks "ignore spelling differences", which uses the site's norm(). */
let CX=null, CHITS=[], CSHOW=100, CTAB=null, CSEQ=0;
const CO={tool:'kwic',q:'',mode:'start',sort:'year',loose:false,w:10,span:5,stat:'ll',min:3,hide:true,n:2,kmin:5,ktx:10,
  y1:'1939',y2:'1949',set:'all',form:'',subj:'',au:''};
const WORD=/[\p{L}\p{M}\p{N}\u0640\u200c\u200d]+/gu, QWORD=/[\p{L}\p{M}\p{N}\u0640\u200c\u200d*?]+/gu;
const TOOLS=[['kwic','کۆنکۆردانس','Concordance'],['dist','دابەشبوون','Distribution'],['coll','هاوڕێوشەکان','Collocates'],
  ['comp','بەراورد','Compare'],['list','لیستی وشەکان','Word list'],['ngram','دەستەواژەکان','N-grams'],['key','وشە کلیلییەکان','Keywords']];
const HINT={
 kwic:'هەموو شوێنەکانی وشەکە لەگەڵ دەوروبەری · Every use of the word in its context.',
 dist:'وشەکە لە کوێ زۆرترە: ساڵ، جۆر، بابەت، نووسەر · Where the word is used: forms, years, genres, subjects, authors.',
 coll:'ئەو وشانەی زۆرجار لە نزیک وشەکەن · Words found near it more often than chance.',
 comp:'چەند وشەیەک بە کۆما جیا بکەوە · Up to five words, separated by commas, compared year by year.',
 list:'هەموو وشەکان بەپێی ژمارە؛ دەتوانیت سەرەتای وشەیەک بنووسیت · Every word form by frequency. Type a beginning to narrow it, or leave it empty.',
 ngram:'ئەو وشانەی زۆرجار پێکەوە دێن · Word sequences that repeat. Type a word to see only sequences with it, or leave it empty.',
 key:'بەشێک هەڵبژێرە؛ ئەو وشانە دەبینیت کە لەوێ زیاتر یان کەمتر لە باقی کۆرپوسەکە بەکار هاتوون · Choose a part of the corpus to see which words it uses more, or less, than the rest.'};
const en=x=>'<bdi dir="ltr">'+x+'</bdi>', bi=s=>{const i=s.indexOf(' · ');return i<0?s:s.slice(0,i+3)+en(s.slice(i+3));};
const cn=x=>Number(x).toLocaleString('en');
const cIsTr=a=>String(a.tr||'').indexOf('بەڵێ')===0;
const cAu=a=>a.author_key?canon(a.author_key):(a.author||'');

function cfold(s){return s.replace(/\u0647\u200c/g,'\u06d5').replace(/[\u064B-\u0652\u0670\u0640\u200c\u200d]/g,'')
  .replace(/\u0643/g,'\u06a9').replace(/[\u064a\u0649]/g,'\u06cc').replace(/[\u0623\u0622\u0625]/g,'\u0627')
  .replace(/\u0624/g,'\u0648').replace(/\u0629/g,'\u06d5').replace(/\u0647$/,'\u06d5').toLowerCase();}

/* ---- index: every text as a list of word numbers ---- */
function cIndex(done,tick){
  if(CX) return done();
  const arts=D.articles.filter(a=>a.text).sort((x,y)=>(+x.vol-+y.vol)||(parseInt(x.issue)-parseInt(y.issue))||(+x.id-+y.id));
  const ids=new Map(), vocab=[], docs=[]; let i=0, N=0;
  (function step(){
    const end=performance.now()+40;
    while(i<arts.length&&performance.now()<end){
      const a=arts[i++], st=[], tk=[]; let m; WORD.lastIndex=0;
      while((m=WORD.exec(a.text))){const f=cfold(m[0]); if(!f) continue;
        let n=ids.get(f); if(n===undefined){n=vocab.length;ids.set(f,n);vocab.push(f);}
        st.push(m.index,m.index+m[0].length); tk.push(n);}
      docs.push({a,s:Uint32Array.from(st),t:Uint32Array.from(tk),at:N}); N+=tk.length;
    }
    if(i<arts.length){tick(Math.round(100*i/arts.length));setTimeout(step,0);}
    else{CX={docs,vocab,N,loose:null};done();}
  })();
}
/* ---- the part of the corpus the reader chose ---- */
function cIn(a){return a.year>=CO.y1&&a.year<=CO.y2&&(CO.set==='all'||(CO.set==='tr')===cIsTr(a))&&
  (!CO.form||(a.form||[]).includes(CO.form))&&(!CO.subj||(a.subj||[]).includes(CO.subj))&&(!CO.au||cAu(a)===CO.au);}
function cPart(){const f=new Uint32Array(CX.vocab.length); let N=0,T=0; const on=CX.docs.map(d=>{const y=cIn(d.a);
  if(y){T++;N+=d.t.length;for(let i=0;i<d.t.length;i++) f[d.t[i]]++;} return y;}); return {f,N,T,on};}
const cWhole=()=>CO.y1<='1939'&&CO.y2>='1949'&&CO.set==='all'&&!CO.form&&!CO.subj&&!CO.au;

/* ---- searching ---- */
function cMatch(q,loose){ // -> one Uint8Array per word of the phrase
  const nf=loose?norm:(x=>x); if(loose&&!CX.loose) CX.loose=CX.vocab.map(norm);
  const V=loose?CX.loose:CX.vocab, parts=(q.replace(/؟/g,'?').match(QWORD)||[]).map(p=>nf(cfold(p))).filter(Boolean);
  return parts.map((p,i)=>{const last=i===parts.length-1, first=i===0, ok=new Uint8Array(V.length); let re=null;
    if(/[*?]/.test(p)) re=new RegExp('^'+p.replace(/[.+^${}()|[\]\\]/g,'\\$&').replace(/\*+/g,'.*').replace(/\?/g,'.')+'$','u');
    for(let j=0;j<V.length;j++){const v=V[j];
      ok[j]=re?re.test(v):CO.mode==='whole'?v===p:CO.mode==='start'?(last?v.startsWith(p):v===p)
        :parts.length===1?v.includes(p):first?v.endsWith(p):last?v.startsWith(p):v===p;}
    return ok;});
}
function cFind(q,loose,on){
  const alts=q.split(/[|،,]/).map(x=>x.trim()).filter(Boolean).map(x=>cMatch(x,loose)).filter(x=>x.length), out=[];
  if(alts.length) CX.docs.forEach((d,di)=>{ if(!on[di]) return; const t=d.t;
    for(let i=0;i<t.length;i++) for(const S of alts){const n=S.length; if(i+n>t.length) continue; let j=0;
      while(j<n&&S[j][t[i+j]]) j++; if(j===n){out.push([di,i,n]);break;}}});
  return out;
}
function cCtx(h,w){const d=CX.docs[h[0]], s=d.s, x=d.a.text, i=h[1], e=i+h[2]-1, last=d.t.length-1, c=v=>v.replace(/\s+/g,' ');
  const b0=Math.max(0,i-w), a1=Math.min(last,e+w);
  return {a:d.a,b:c(x.slice(s[2*b0],s[2*i])),k:c(x.slice(s[2*i],s[2*e+1])),r:c(x.slice(s[2*e+1],s[2*a1+1]))};}
function cSort(){
  if(CO.sort==='year') return;
  if(CO.sort==='random'){let r=7; for(let i=CHITS.length-1;i>0;i--){r=(r*16807)%2147483647;const j=r%(i+1);[CHITS[i],CHITS[j]]=[CHITS[j],CHITS[i]];} return;}
  const at=(h,o)=>{const d=CX.docs[h[0]], j=o<0?h[1]+o:h[1]+h[2]-1+o; return j>=0&&j<d.t.length?CX.vocab[d.t[j]]:'';};
  const col=new Intl.Collator(['ckb','ku-Arab','fa']), g=CO.sort==='before'?-1:1;
  CHITS=CHITS.map(h=>[at(h,g),at(h,2*g),h]).sort((x,y)=>col.compare(x[0],y[0])||col.compare(x[1],y[1])).map(x=>x[2]);}

/* ---- statistics ---- */
function cLL(a,b,n1,n2){ // Dunning's log-likelihood: a of n1 words here, b of n2 words there
  const c=n1-a,d=n2-b,n=n1+n2,k=a+b,m=c+d,g=(o,e)=>o>0?o*Math.log(o/e):0;
  return 2*(g(a,n1*k/n)+g(b,n2*k/n)+g(c,n1*m/n)+g(d,n2*m/n));}

/* ---- running a tool ---- */
function cHash(){const h=CO.q||CO.tool!=='kwic'?'#c/'+encodeURIComponent(CO.q)+(CO.tool!=='kwic'?'/'+CO.tool:''):'';
  HASHLOCK=true;try{history.replaceState(null,'',location.pathname+location.search+h);}catch(e){}HASHLOCK=false;}
function cX(){const b=$('cx'); if(b) b.hidden=!$('cq').value;}
function cRun(q){
  if($('cq')){ if(q!==undefined){CO.q=q;$('cq').value=q;} else CO.q=$('cq').value.trim(); cX(); }
  CSHOW=100; CHITS=[]; CTAB=null; const R=$('cres'), my=++CSEQ; cHash();
  if(!CO.q&&!/^(list|ngram|key)$/.test(CO.tool)){R.innerHTML='';$('n').textContent=AD(0);return;}
  const wait=x=>{R.innerHTML='<div class="empty" role="status">دەقەکان ئامادە دەکرێن · Working on the texts'+x+'</div>';};
  wait('…');
  cIndex(()=>setTimeout(()=>{ if(MODE!=='conc'||my!==CSEQ) return;
    const P=cPart(); if(!P.T){R.innerHTML='<div class="empty">هیچ دەقێک لەم بەشەدا نییە · No texts match these filters.</div>';return;}
    if(/^(kwic|dist|coll)$/.test(CO.tool)){
      CHITS=cFind(CO.q,CO.loose,P.on);
      if(!CHITS.length) return cNone(P);
      $('n').textContent=AD(CHITS.length); $('nlab').textContent='ئەنجام';
    }
    ({kwic:cKwic,dist:cDist,coll:cColl,comp:cComp,list:cList,ngram:cNgram,key:cKey})[CO.tool](P);
  },20),p=>wait(': '+p+'%'));
}
function cNone(P){const m=CO.loose?0:cFind(CO.q,true,P.on).length; $('n').textContent=AD(0);
  $('cres').innerHTML='<div class="empty">هیچ نەدۆزرایەوە · No results'+(m?`<br><br><button class="ghost" id="cl2">بە پشتگوێخستنی جیاوازیی ڕێنووس: ${AD(m)} ئەنجام · ${cn(m)} if spelling differences are ignored</button>`:'')+'</div>';
  if(m) $('cl2').onclick=()=>{CO.loose=true;$('clo').checked=true;cRun();};}
function cYears(P){const w={}; CX.docs.forEach((d,i)=>{if(P.on[i]) w[d.a.year]=(w[d.a.year]||0)+d.t.length;}); return w;}

function cHead(P){const by={}, texts=new Set(), w=cYears(P);
  CHITS.forEach(h=>{const a=CX.docs[h[0]].a;by[a.year]=(by[a.year]||0)+1;texts.add(h[0]);});
  const ys=Object.keys(w).sort(), rate=y=>1e4*(by[y]||0)/w[y], mx=Math.max(...ys.map(rate));
  return `<div class="stats"><b>${AD(CHITS.length)}</b> ئەنجام لە <b>${AD(texts.size)}</b> بابەتدا · ${en(`${cn(CHITS.length)} hits in ${cn(texts.size)} texts · ${(1e4*CHITS.length/P.N).toFixed(2)} per 10,000 words`)}</div>
    <div class="cyr" style="grid-template-columns:repeat(${ys.length},1fr)" role="img" aria-label="Hits per year: ${ys.map(y=>y+': '+(by[y]||0)).join(', ')}">${ys.map(y=>`<div title="${y}: ${by[y]||0} hits, ${rate(y).toFixed(2)} per 10,000 words"><b>${by[y]||0}</b><i style="height:${Math.round(60*rate(y)/mx)}px"></i>${y}</div>`).join('')}</div>
    <p class="chint">ژمارە: چەند جار؛ بەرزی: بۆ هەر ١٠٬٠٠٠ وشە · <bdi dir="ltr">Numbers are hits; bar height is the rate per 10,000 words.</bdi></p>`;}
function cRow(h,i){const c=cCtx(h,CO.w),a=c.a;
  return `<button class="kr" data-h="${i}"><span class="b"><span>${esc(c.b)}</span></span><span class="k">${esc(c.k)}</span><span class="a">${esc(c.r)}</span><span class="m"><b>${AD(a.year)}</b> · ژ${AD(a.issue)}${a.pages?' · ل'+AD(a.pages):''} · ${esc(a.title)}</span></button>`;}
function cKwic(P){cSort(); const n=CHITS.length;
  $('cres').innerHTML=cHead(P)+`<div class="kw">${CHITS.slice(0,CSHOW).map(cRow).join('')}</div>${n>CSHOW?`<button class="ghost cmore" id="cmore">زیاتر پیشان بدە · Show more (${cn(n-CSHOW)})</button>`:''}`;
  if(n>CSHOW) $('cmore').onclick=()=>{const k=document.querySelector('.kw');
    k.insertAdjacentHTML('beforeend',CHITS.slice(CSHOW,CSHOW+200).map((h,i)=>cRow(h,CSHOW+i)).join('')); CSHOW+=200;
    if(CSHOW>=n) $('cmore').remove(); else $('cmore').textContent='زیاتر پیشان بدە · Show more ('+cn(n-CSHOW)+')';};
}
/* a table: cols [label, 'w' for a word that opens its concordance | 'n' number | 't' text]; rows of values */
function cTable(title,cols,rows,max){
  return `<div class="ctab">${title?`<h3>${title}</h3>`:''}<div class="cscr"><table><thead><tr>${cols.map(c=>`<th class="${c[1]}">${c[0]}</th>`).join('')}</tr></thead><tbody>${rows.slice(0,max||200).map(r=>'<tr>'+r.map((v,i)=>cols[i][1]==='w'?`<td class="w"><button data-k="${esc(v).replace(/"/g,'&quot;')}">${esc(v)}</button></td>`:`<td class="${cols[i][1]}">${cols[i][1]==='n'?(Number.isInteger(v)?cn(v):v.toFixed(2)):esc(v)}</td>`).join('')+'</tr>').join('')}</tbody></table></div>${rows.length>(max||200)?`<p class="chint">${cn(max||200)} لە ${cn(rows.length)} پیشان دراوە؛ هەمووی لە CSVدایە · Showing ${cn(max||200)} of ${cn(rows.length)}; the download has them all.</p>`:''}</div>`;}
const PT='بۆ ١٠٬٠٠٠ · per 10k', HT='جار · Hits', TX='دەق · Texts', WD='وشە · Word';

function cDist(P){
  const tot={},hit={},txt={}, add=(o,k,n)=>{o[k]=(o[k]||0)+n;};
  const cats=a=>[['ساڵ · Year',[a.year]],['وەرگێڕان · Translation',[cIsTr(a)?'وەرگێڕان · Marked as translation':'ئەوانی تر · Not marked']],['جۆر · Genre',a.form||[]],['بابەت · Subject',a.subj||[]],['نووسەر · Author',[cAu(a)||'—']]];
  CX.docs.forEach((d,i)=>{if(P.on[i]) cats(d.a).forEach(([g,v])=>v.forEach(x=>add(tot,g+'\t'+x,d.t.length)));});
  const per={}; CHITS.forEach(h=>add(per,h[0],1));
  Object.keys(per).forEach(i=>cats(CX.docs[i].a).forEach(([g,v])=>v.forEach(x=>{add(hit,g+'\t'+x,per[i]);add(txt,g+'\t'+x,1);})));
  const forms={}; CHITS.forEach(h=>{const d=CX.docs[h[0]];let s='';for(let j=0;j<h[2];j++) s+=(j?' ':'')+CX.vocab[d.t[h[1]+j]];add(forms,s,1);});
  const F=Object.entries(forms).sort((a,b)=>b[1]-a[1]).map(([w,n])=>[w,n,100*n/CHITS.length]);
  const all=[['group','value','hits','texts','words_in_group','per_10000']]; F.forEach(r=>all.push(['form',r[0],r[1],'','','']));
  let o=cHead(P);
  const W=1000,bars=CHITS.map(h=>((CX.docs[h[0]].at+h[1])/CX.N*W).toFixed(1));
  o+=`<div class="ctab"><h3>شوێنەکانی لە سەرەتاوە تا کۆتایی گۆڤارەکە · Where it falls across the whole run, 1939 to 1949</h3><svg class="cbar" viewBox="0 0 ${W} 40" preserveAspectRatio="none" role="img" aria-label="Position of each hit across the run"><path d="${[...new Set(bars)].map(x=>'M'+x+' 0V40').join('')}"/></svg></div>`;
  o+=cTable('شێوەکانی وشەکە · Word forms',[[WD,'w'],[HT,'n'],['%','n']],F,25)+'<div class="cg2">';
  ['ساڵ · Year','وەرگێڕان · Translation','جۆر · Genre','بابەت · Subject','نووسەر · Author'].forEach(g=>{
    let rows=Object.keys(hit).filter(k=>k.startsWith(g+'\t')).map(k=>[k.slice(g.length+1),hit[k],txt[k],1e4*hit[k]/tot[k]]);
    rows.sort(g.startsWith('ساڵ')?(a,b)=>a[0]<b[0]?-1:1:(a,b)=>b[1]-a[1]);
    rows.forEach(r=>all.push([g.split(' · ')[1],r[0],r[1],r[2],tot[g+'\t'+r[0]],r[3].toFixed(3)]));
    o+=cTable(g,[[g,'t'],[HT,'n'],[TX,'n'],[PT,'n']],rows,15);});
  $('cres').innerHTML=o+'</div><p class="chint">دەقێک دەتوانێت لە زیاتر لە جۆرێک یان بابەتێکدا بێت · <bdi dir="ltr">A text can belong to more than one genre or subject, so those columns can add up to more than the total.</bdi></p>';
  CTAB=['distribution',all];
}
function cColl(P){
  const O=new Map(), T=new Map(); let W=0;
  let cur=-1,seen=null; CHITS.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]).forEach(h=>{const d=CX.docs[h[0]];
    if(h[0]!==cur){cur=h[0];seen=new Uint8Array(d.t.length);}
    seen[h[1]]=2; for(let j=1;j<h[2];j++) seen[h[1]+j]=2;
    for(let j=Math.max(0,h[1]-CO.span);j<=Math.min(d.t.length-1,h[1]+h[2]-1+CO.span);j++) if(!seen[j]){seen[j]=1;W++;const w=d.t[j];O.set(w,(O.get(w)||0)+1);
      if(T.get(w)===undefined) T.set(w,new Set()); T.get(w).add(h[0]);}});
  const top=new Set(); if(CO.hide) [...P.f.keys()].sort((a,b)=>P.f[b]-P.f[a]).slice(0,100).forEach(x=>top.add(x));
  let rows=[]; O.forEach((o,w)=>{ if(o<CO.min||top.has(w)) return; const f=P.f[w], e=f*W/P.N; if(o<=e) return;
    rows.push([CX.vocab[w],o,f,T.get(w).size,cLL(o,f-o,W,P.N-W),Math.log2(o/e),14+Math.log2(2*o/(CHITS.length+f))]);});
  const k={ll:4,mi:5,dice:6,f:1}[CO.stat]; rows.sort((a,b)=>b[k]-a[k]);
  $('cres').innerHTML=cHead(P)+(rows.length?cTable('',[[WD,'w'],['لە نزیک · Near it','n'],['لە هەموو بەشەکە · In all','n'],[TX,'n'],['Log-likelihood','n'],['MI','n'],['logDice','n']],rows):'<div class="empty">هیچ هاوڕێوشەیەک نەدۆزرایەوە · No collocates at this minimum.</div>')+
   '<p class="chint">Log-likelihood: چەندە دڵنیاین کە ڕێکەوت نییە · <bdi dir="ltr">how sure we can be it is not chance (above 3.84 = p &lt; 0.05 for one test).</bdi> MI: چەندە بەهێزە، بەڵام وشەی دەگمەن بەرز دەکاتەوە · <bdi dir="ltr">how strong the link is, but it favours rare words.</bdi> logDice: بەهێزی، بێ ئەوەی بە قەبارەی کۆرپوس بگۆڕێت · <bdi dir="ltr">strength that does not depend on corpus size (maximum 14).</bdi></p>';
  CTAB=['collocates',[['word','near','total','texts','log_likelihood','MI','logDice']].concat(rows.map(r=>r.map(v=>typeof v==='number'&&!Number.isInteger(v)?v.toFixed(3):v)))];
}
function cComp(P){
  const ws=CO.q.split(/[|،,]/).map(x=>x.trim()).filter(Boolean).slice(0,5), w=cYears(P), ys=Object.keys(w).sort();
  const S=ws.map(q=>{const by={};const H=cFind(q,CO.loose,P.on);H.forEach(h=>{const y=CX.docs[h[0]].a.year;by[y]=(by[y]||0)+1;});return {q,n:H.length,by,r:ys.map(y=>1e4*(by[y]||0)/w[y])};});
  const mx=Math.max(.0001,...S.flatMap(s=>s.r)), W=760,Hh=260,l=44,X=i=>ys.length<2?W/2:l+i*(W-l-16)/(ys.length-1),Y=v=>Hh-28-v/mx*(Hh-48), dash=['','7 4','2 4','10 4 2 4','4 2'];
  const step=[0,.25,.5,.75,1].map(f=>f*mx);
  $('n').textContent=AD(S.reduce((a,s)=>a+s.n,0)); $('nlab').textContent='ئەنجام';
  $('cres').innerHTML=`<div class="ctab"><h3>${PT}</h3><div class="cleg">${S.map((s,i)=>`<span><svg width="30" height="10"><line x1="0" x2="30" y1="5" y2="5" class="s${i}" stroke-dasharray="${dash[i]}"/></svg>${esc(s.q)} (${cn(s.n)})</span>`).join('')}</div>
   <svg class="cline5" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Rate per 10,000 words by year">${step.map(v=>`<line class="g" x1="${l}" x2="${W-16}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${l-6}" y="${Y(v)+4}" text-anchor="end">${v.toFixed(mx<2?2:1)}</text>`).join('')}${ys.map((y,i)=>`<text x="${X(i)}" y="${Hh-8}" text-anchor="middle">${y}</text>`).join('')}
   ${S.map((s,k)=>`<polyline class="s${k}" stroke-dasharray="${dash[k]}" points="${s.r.map((v,i)=>X(i)+','+Y(v)).join(' ')}"/>${s.r.map((v,i)=>`<circle class="s${k}" cx="${X(i)}" cy="${Y(v)}" r="3.5"><title>${esc(s.q)}, ${ys[i]}: ${s.by[ys[i]]||0} hits, ${v.toFixed(2)} per 10,000</title></circle>`).join('')}`).join('')}</svg></div>`+
   cTable('ژمارەی جارەکان · Hits',[['ساڵ · Year','t']].concat(S.map(s=>[esc(s.q),'n'])),ys.map(y=>[y].concat(S.map(s=>s.by[y]||0))))+
   (ws.length<2?'<p class="chint">بۆ بەراورد، وشەیەکی تر دوای کۆما زیاد بکە · <bdi dir="ltr">Add another word after a comma to compare.</bdi></p>':'');
  CTAB=['comparison',[['year','words_in_year'].concat(ws.flatMap(q=>[q+' hits',q+' per_10000']))].concat(ys.map((y,i)=>[y,w[y]].concat(S.flatMap(s=>[s.by[y]||0,s.r[i].toFixed(3)]))))];
}
function cTexts(P){const r=new Uint32Array(CX.vocab.length), last=new Int32Array(CX.vocab.length).fill(-1);
  CX.docs.forEach((d,i)=>{if(P.on[i]) for(const w of d.t) if(last[w]!==i){last[w]=i;r[w]++;}}); return r;}
function cList(P){
  const rng=cTexts(P), ok=CO.q?cMatch(CO.q.split(/[\s،,|]/)[0],CO.loose)[0]:null, ix=[]; let types=0,once=0;
  P.f.forEach((n,i)=>{if(n){types++;if(n===1)once++;if((!ok||ok[i])&&n>=CO.min) ix.push(i);}});
  ix.sort((a,b)=>P.f[b]-P.f[a]); const rows=ix.map(i=>[CX.vocab[i],P.f[i],rng[i],1e4*P.f[i]/P.N]);
  $('n').textContent=AD(rows.length); $('nlab').textContent='وشە';
  $('cres').innerHTML=`<div class="stats">${en(`${cn(P.N)} running words · ${cn(types)} different word forms · ${cn(once)} occur once · ${cn(P.T)} texts`)}</div>`+cTable('',[[WD,'w'],[HT,'n'],[TX,'n'],[PT,'n']],rows)+
   '<p class="chint">هەر شێوەیەک بە جیا ژمێردراوە (زمان و زمانی دوو وشەن) · <bdi dir="ltr">Each written form is counted separately; endings are not stripped.</bdi></p>';
  CTAB=['wordlist',[['word','hits','texts','per_10000']].concat(rows.map(r=>[r[0],r[1],r[2],r[3].toFixed(4)]))];
}
function cNgram(P){
  const V=CX.vocab.length, ok=CO.q?cMatch(CO.q.split(/[\s،,|]/)[0],CO.loose)[0]:null, min=Math.max(2,CO.min), n=CO.n;
  // grow sequences one word at a time, keeping only those that are frequent enough at every length
  let ids=CX.docs.map((d,i)=>P.on[i]?Int32Array.from(d.t,w=>P.f[w]>=min?w:-1):null), cnt=null, name=null;
  for(let k=2;k<=n;k++){const m=new Map();
    CX.docs.forEach((d,i)=>{const a=ids[i]; if(a) for(let j=0;j+k<=d.t.length;j++){const w=d.t[j+k-1]; if(a[j]<0||P.f[w]<min) continue; const key=a[j]*V+w; m.set(key,(m.get(key)||0)+1);}});
    const no=new Map(), nn=[]; cnt=[]; m.forEach((c,key)=>{if(c>=min){no.set(key,nn.length);const p=Math.floor(key/V),w=key-p*V;nn.push(k===2?[p,w]:name[p].concat(w));cnt.push(c);}});
    ids=ids.map((a,i)=>{if(!a) return null; const d=CX.docs[i],b=new Int32Array(d.t.length).fill(-1);
      for(let j=0;j+k<=d.t.length;j++) if(a[j]>=0){const x=no.get(a[j]*V+d.t[j+k-1]); if(x!==undefined) b[j]=x;} return b;}); name=nn;}
  const rng=new Uint32Array(name.length), last=new Int32Array(name.length).fill(-1);
  ids.forEach((a,i)=>{if(a) for(const x of a) if(x>=0&&last[x]!==i){last[x]=i;rng[x]++;}});
  let rows=[]; name.forEach((g,i)=>{if(!ok||g.some(w=>ok[w])) rows.push([g.map(w=>CX.vocab[w]).join(' '),cnt[i],rng[i],1e4*cnt[i]/P.N]);});
  rows.sort((a,b)=>b[1]-a[1]||b[2]-a[2]);
  $('n').textContent=AD(rows.length); $('nlab').textContent='دەستەواژە';
  $('cres').innerHTML=rows.length?cTable('',[['دەستەواژە · Sequence','w'],[HT,'n'],[TX,'n'],[PT,'n']],rows)+'<p class="chint">ئەوانەی تەنیا لە یەک دوو دەقدان لەوانەیە ناونیشان یان دووبارەبوونەوە بن · <bdi dir="ltr">A sequence found in only one or two texts may be a heading or a refrain, so check the Texts column.</bdi></p>':'<div class="empty">هیچ نەدۆزرایەوە · Nothing repeats that often.</div>';
  CTAB=['ngrams',[['sequence','hits','texts','per_10000']].concat(rows.map(r=>[r[0],r[1],r[2],r[3].toFixed(4)]))];
}
const PART=['y1','y2','set','form','subj','au'], ALL={y1:'1939',y2:'1949',set:'all',form:'',subj:'',au:''};
const PRESET=[['وەرگێڕان · Translations',{set:'tr'}],['شیعر · Poetry',{form:'شیعر'}],['چیرۆک · Stories',{form:'چیرۆک'}],['زانست · Science',{subj:'زانست'}],['ژنان · Women',{subj:'ژنان'}],['مێژوو · History',{subj:'مێژوو'}],['1939–1942',{y2:'1942'}],['1946–1949',{y1:'1946'}]];
const cPick=o=>{const x={};PART.forEach(k=>x[k]=o[k]);return x;};
let cOther={...ALL,set:'tr'}; // keywords keeps its own part, so it never narrows the other tools
function cTool(t){ if((t==='key')!==(CO.tool==='key')){const now=cPick(CO);Object.assign(CO,cOther);cOther=now;} CO.tool=t; }
function cKey(P){
  if(cWhole()||!(CX.N-P.N)){ $('n').textContent=AD(0); $('cres').innerHTML='<div class="empty">بەشێک هەڵبژێرە · Choose a part of the corpus above. The whole corpus has nothing to be compared with.</div>'; return;}
  const V=CX.vocab.length, F=new Uint32Array(V), TT=new Uint32Array(V), last=new Int32Array(V).fill(-1);
  CX.docs.forEach((d,i)=>{for(const w of d.t){F[w]++;if(last[w]!==i){last[w]=i;TT[w]++;}}});
  const N2=CX.N-P.N, rng=cTexts(P), top=new Set(), more=[], less=[];
  if(CO.hide) [...F.keys()].sort((x,y)=>F[y]-F[x]).slice(0,100).forEach(x=>top.add(x));
  for(let i=0;i<V;i++){ if(top.has(i)||!F[i]) continue; const a=P.f[i], b=F[i]-a, up=a/P.N>b/N2;
    if((up?a:b)<CO.kmin||(up?rng[i]:TT[i]-rng[i])<CO.ktx) continue;
    const ll=cLL(a,b,P.N,N2); if(ll<15.13) continue;
    (up?more:less).push([CX.vocab[i],a,b,up?rng[i]:TT[i]-rng[i],1e4*a/P.N,1e4*b/N2,ll,Math.log2((a+.5)/P.N/((b+.5)/N2))]);}
  [more,less].forEach(x=>x.sort((p,q)=>q[6]-p[6]));
  $('n').textContent=AD(more.length+less.length); $('nlab').textContent='وشە';
  const cols=t=>[[WD,'w'],['لێرە · Here','n'],['لە باقیدا · Rest','n'],[t,'n'],['لێرە، ١٠٬٠٠٠ · Here per 10k','n'],['باقی، ١٠٬٠٠٠ · Rest per 10k','n'],['Log-likelihood','n'],['Log ratio','n']];
  const none='<div class="ctab"><p class="chint">هیچ · None at these limits.</p></div>';
  $('cres').innerHTML=`<div class="stats">${en(`${cn(P.N)} words in ${cn(P.T)} texts, compared with the other ${cn(N2)} words in ${cn(CX.docs.length-P.T)} texts`)}</div>`+
   '<h3 class="ch">لێرە زیاترن · Used more here</h3>'+(more.length?cTable('',cols('دەق لێرە · Texts here'),more,60):none)+
   '<h3 class="ch">لێرە کەمترن · Used less here</h3>'+(less.length?cTable('',cols('دەقی باقی · Texts in rest'),less,60):none)+
   '<p class="chint">تەنیا ئەو وشانەی جیاوازییەکەیان بە ڕێکەوت نییە (p &lt; 0.0001) · <bdi dir="ltr">Only differences very unlikely to be chance are listed (p &lt; 0.0001), strongest evidence first. Log ratio 1 means twice as frequent here, 2 four times, −1 half.</bdi> <bdi dir="ltr">Spelling and word division are not the same in every year (لەسەر and لە سەر), so when you compare years some keywords are only spelling.</bdi></p>';
  CTAB=['keywords',[['word','here','rest','texts','here_per_10000','rest_per_10000','log_likelihood','log_ratio']].concat(more.concat(less).map(r=>r.map(v=>typeof v==='number'&&!Number.isInteger(v)?v.toFixed(3):v)))];
}

/* ---- opening a hit, download ---- */
function cOpen(i){const h=CHITS[i], d=CX.docs[h[0]], x=d.a.text; openRd(d.a.id);
  let o='',p=0; CHITS.filter(g=>g[0]===h[0]).sort((g,k)=>g[1]-k[1]).forEach(g=>{const s=d.s[2*g[1]], e=d.s[2*(g[1]+g[2]-1)+1];
    if(s<p) return; o+=esc(x.slice(p,s))+'<mark'+(g===h?' class="here"':'')+'>'+esc(x.slice(s,e))+'</mark>'; p=e;});
  $('rdB').innerHTML=t11Block(d.a)+o+esc(x.slice(p));
  const m=$('rdB').querySelector('.here'); if(m) m.scrollIntoView({block:'center'});}
function cCsv(){
  let t=CTAB; if(CO.tool==='kwic'&&CHITS.length) t=['concordance',[['year','volume','issue','pages','author','title','translation','left_context','keyword','right_context','url']].concat(CHITS.map(h=>{const c=cCtx(h,CO.w),a=c.a;
    return [a.year,a.vol,a.issue,a.pages,cAu(a),a.title,cIsTr(a)?'yes':'no',c.b.trim(),c.k,c.r.trim(),location.origin+location.pathname+'#a/'+a.id];}))];
  if(!t) return; const q=v=>'"'+String(v==null?'':v).replace(/"/g,'""')+'"';
  const u=URL.createObjectURL(new Blob(['\ufeff'+t[1].map(r=>r.map(q).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
  const l=document.createElement('a'); l.href=u; l.download='gelawej-'+t[0]+'.csv'; document.body.appendChild(l); l.click(); l.remove(); setTimeout(()=>URL.revokeObjectURL(u),5000);}

/* ---- the form ---- */
function paintConc(){
  const sel=(k,lab,o)=>`<label>${lab?`<span>${lab}</span>`:''}<select data-c="${k}">${o.map(x=>`<option value="${esc(x[0]).replace(/"/g,'&quot;')}"${String(CO[k])===String(x[0])?' selected':''}>${esc(x[1])}</option>`).join('')}</select></label>`;
  const T=CO.tool, uses=s=>s.split(' ').includes(T), nums=a=>a.map(x=>[x,x]);
  const vals=k=>TAGS.filter(t=>t.kind===k&&!(k==='form'&&t.value==='وەرگێڕان')).map(t=>[t.value,t.value+' ('+t.ids.length+')']);
  if(!paintConc.au){const c={}; D.articles.forEach(a=>{const k=cAu(a);if(k)c[k]=(c[k]||0)+1;}); paintConc.au=Object.entries(c).sort((a,b)=>b[1]-a[1]).map(x=>[x[0],x[0]+' ('+x[1]+')']);}
  const Y=[];for(let y=1939;y<=1949;y++)Y.push([y,y]);
  $('nlab').textContent='ئەنجام'; $('n').textContent=AD(CHITS.length);
  $('list').innerHTML=`<div class="ctools" role="group" aria-label="Tools">${TOOLS.map(t=>`<button data-t="${t[0]}" aria-pressed="${t[0]===T}">${t[1]}<small>${t[2]}</small></button>`).join('')}</div>
   <form class="cform" id="cf">${T==='key'?`<div class="big">${bi(HINT[T])}</div><div class="cex cpre">${PRESET.map((p,i)=>`<button type="button" data-p="${i}" aria-pressed="${JSON.stringify(cPick(CO))===JSON.stringify({...ALL,...p[1]})}">${p[0]}</button>`).join('')}</div>`:`<label class="big" for="cq">${bi(HINT[T])}</label>
    <div class="cline"><span class="cbox"><input id="cq" type="search" autocomplete="off" enterkeyhint="search" value="${esc(CO.q).replace(/"/g,'&quot;')}" placeholder="${T==='comp'?'وەرگێڕ، تەرجەمە':'وشەیەک بنووسە · Type a word'}"><button type="button" id="cx" aria-label="سڕینەوە · Clear" title="سڕینەوە · Clear">✕</button></span><button id="cgo">بگەڕێ · Search</button></div>`}
    <div class="copts">
     ${T==='key'?'':sel('mode','',[['start','وشەکە بەمە دەست پێ بکات · Starts with'],['whole','تەنیا ئەم وشەیە · Whole word'],['any','لە هەر شوێنێکی وشەکەدا · Anywhere in the word']])}
     ${uses('kwic')?sel('sort','',[['year','ڕیزکردن بە ساڵ · Sort by year'],['before','بە وشەی پێشتر · By word before'],['after','بە وشەی دواتر · By word after'],['random','هەڕەمەکی · Random order']])+sel('w','وشە لە هەر لایەک · Words each side',nums([5,10,20])):''}
     ${uses('coll')?sel('span','دووری · Distance',nums([1,2,3,4,5,10]))+sel('stat','ڕیزکردن · Rank by',[['ll','Log-likelihood'],['dice','logDice'],['mi','MI'],['f','جار · Hits']]):''}
     ${uses('ngram')?sel('n','درێژی · Length',nums([2,3,4,5])):''}
     ${uses('coll list ngram')?sel('min','کەمترین جار · At least',nums([1,2,3,5,10,20])):''}
     ${uses('key')?sel('kmin','کەمترین جار · At least, hits',nums([3,5,10,20,50]))+sel('ktx','کەمترین دەق · At least, texts',nums([1,2,3,5,10,20])):''}
     ${uses('coll key')?`<label><input type="checkbox" id="chi"${CO.hide?' checked':''}> ١٠٠ وشە باوەکە بشارەوە · Hide the 100 commonest words</label>`:''}
     ${T==='key'?'':`<label><input type="checkbox" id="clo"${CO.loose?' checked':''}> جیاوازیی ڕێنووس پشتگوێ بخە · Ignore spelling differences (ڕ/ر، ێ/ی، ۆ/و)</label>`}
     <button type="button" class="ghost" id="ccsv">داگرتنی CSV · Download</button></div>
    <details class="cpart" id="cpart"${cWhole()||T==='key'?'':' open'}><summary>بەشێک لە کۆرپوسەکە هەڵبژێرە · Choose part of the corpus</summary><div class="copts">
     ${sel('y1','لە · From',Y)}${sel('y2','تا · To',Y)}
     ${sel('set','',[['all','هەموو دەقەکان · All texts'],['tr','تەنیا وەرگێڕان · Translations only'],['or','بێ وەرگێڕان · Without translations']])}
     ${sel('form','جۆر · Genre',[['','هەموو · All']].concat(vals('form')))}${sel('subj','بابەت · Subject',[['','هەموو · All']].concat(vals('subj')))}${sel('au','نووسەر · Author',[['','هەموو · All']].concat(paintConc.au))}
     ${cWhole()||T==='key'?'':'<button type="button" class="ghost" id="call">هەموو کۆرپوسەکە · Whole corpus</button>'}</div></details>
    ${T==='key'?'':`<div class="cex"><span>نموونە · Try:</span>${(T==='comp'?['وەرگێڕ، تەرجەمە','ئازادی، نیشتمان']:['زمان','وەرگێڕ','تەرجەمە','نیشتمان','*نامە','زمانی کوردی']).map(w=>`<button type="button" data-w="${w}">${w}</button>`).join('')}<span>* = هەر چەند پیتێک · any letters &nbsp; ? = یەک پیت · one letter</span></div>`}</form><div id="cres"></div>`;
  const again=()=>{if($('cq'))CO.q=$('cq').value.trim();paintConc();};
  if($('cx')){cX(); $('cq').addEventListener('input',cX); $('cx').onclick=()=>{cRun('');$('cq').focus();};}
  $('cf').onsubmit=e=>{e.preventDefault();if($('cq'))$('cq').blur();cRun();if(innerWidth<=700)$('cres').scrollIntoView({block:'start'});};
  document.querySelectorAll('.ctools button').forEach(b=>b.onclick=()=>{if($('cq'))CO.q=$('cq').value.trim();cTool(b.dataset.t);paintConc();const x=document.querySelector('.ctools [aria-pressed=true]');if(x)x.focus({preventScroll:true});});
  document.querySelectorAll('[data-c]').forEach(s=>s.onchange=()=>{const k=s.dataset.c;CO[k]=/^(w|span|min|n|kmin|ktx)$/.test(k)?+s.value:s.value;
    if(CO.y1>CO.y2){if(k==='y1')CO.y2=CO.y1;else CO.y1=CO.y2;} const op=$('cpart').open; again(); $('cpart').open=op; const z=document.querySelector('[data-c="'+k+'"]'); if(z)z.focus({preventScroll:true});});
  document.querySelectorAll('.cpre [data-p]').forEach(b=>b.onclick=()=>{const op=$('cpart').open;Object.assign(CO,ALL,PRESET[+b.dataset.p][1]);paintConc();$('cpart').open=op;});
  if($('clo')) $('clo').onchange=e=>{CO.loose=e.target.checked;cRun();}; if($('chi')) $('chi').onchange=e=>{CO.hide=e.target.checked;cRun();};
  if($('call')) $('call').onclick=()=>{Object.assign(CO,ALL);again();};
  $('ccsv').onclick=cCsv;
  document.querySelectorAll('.cex [data-w]').forEach(b=>b.onclick=()=>{cRun(b.dataset.w);if(innerWidth<=700)$('cres').scrollIntoView({block:'start'});});
  $('cres').onclick=e=>{const b=e.target.closest('.kr'),k=e.target.closest('[data-k]'); if(b) cOpen(+b.dataset.h);
    else if(k){if(CO.tool==='key') cOther=cPick(CO); CO.tool='kwic';CO.mode='whole';CO.q=k.dataset.k;paintConc();scrollTo(0,$('list').getBoundingClientRect().top+scrollY-10);}};
  if(CO.q||/^(list|ngram|key)$/.test(T)) cRun(CO.q); else cHash();
}
