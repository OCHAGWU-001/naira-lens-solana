let pools=[],kind='trending',usdNgn=null,solNgn=null;
let watch=[];try{watch=JSON.parse(localStorage.getItem('nairaWatch')||'[]')}catch{watch=[]}
const $=id=>document.getElementById(id);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=v=>{const n=Number(v);return Number.isFinite(n)?n:null};
const fmt=(v,d=2)=>{const n=num(v);return n==null?'—':n.toLocaleString(undefined,{maximumFractionDigits:d})};
const money=v=>{const n=num(v);return n==null?'—':'$'+fmt(n,Math.abs(n)<0.01?6:2)};
const naira=v=>{const n=num(v);return n==null||!usdNgn?'—':'₦'+fmt(n*usdNgn,Math.abs(n*usdNgn)<1?4:2)};
function toast(msg){const t=$('toast');t.textContent=msg;t.classList.add('show');clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove('show'),3200)}
async function fetchJson(url,ms=15000){const c=new AbortController();const h=setTimeout(()=>c.abort(),ms);try{const r=await fetch(url,{signal:c.signal});const d=await r.json();if(!r.ok)throw new Error(d.error||('HTTP '+r.status));return d}finally{clearTimeout(h)}}
async function loadFx(){try{const d=await fetchJson('/api/fx');usdNgn=num(d.usd_ngn);solNgn=num(d.sol_ngn);$('fx').textContent=d.live?`SOL $${fmt(d.sol_usd)} · ₦${fmt(d.sol_ngn,0)} · $1=₦${fmt(d.usd_ngn,0)}`:'SOL/₦ unavailable'}catch{$('fx').textContent='SOL/₦ unavailable'}}
async function load(){$('banner').textContent='Loading CoinGecko Solana pool data…';
 try{const d=await fetchJson('/api/pools?kind='+encodeURIComponent(kind));pools=Array.isArray(d.pools)?d.pools:[];
 $('banner').textContent=(d.live?'● LIVE · ':'⚠ SAMPLE FALLBACK · ')+String(d.source||'')+' · Updated '+new Date().toLocaleTimeString()+' · Not financial advice';
 }catch(e){pools=[];$('banner').textContent='Could not load pools: '+e.message+' — tap Refresh to retry.'}
 render()}
const PARTS=[['liquidity','Liquidity',30],['activity','Activity',20],['age','Pool age',20],['stability','Stability',15],['trades','Trades',15]];
function breakdown(s){return `<div class="breakdown" aria-label="Shield Score breakdown">${PARTS.map(([k,label,max])=>{const v=Math.max(0,Math.min(max,num(s.parts?.[k])||0));return `<div class="bar"><span>${label}</span><span class="track"><span class="fill" style="display:block;width:${Math.round(v/max*100)}%"></span></span><span>${v}/${max}</span></div>`}).join('')}</div>`}
function sorted(list){const mode=$('sort').value;const key={shield:p=>p.shield?.score||0,liquidity:p=>num(p.liquidity_usd)||0,volume:p=>num(p.volume_24h_usd)||0,age:p=>p.shield?.age_hours||0,change:p=>Math.abs(num(p.price_change_24h)||0)}[mode];return [...list].sort((a,b)=>key(b)-key(a))}
function render(){const q=$('search').value.trim().toLowerCase(),min=Number($('filter').value)||0;
 let list=pools.filter(p=>(p.shield?.score||0)>=min&&(!q||[p.symbol,p.name,p.mint,p.dex].join(' ').toLowerCase().includes(q)));
 list=sorted(list);
 const stats=[['Pools shown',list.length],['Avg Shield',list.length?Math.round(list.reduce((a,p)=>a+(p.shield?.score||0),0)/list.length):'—'],['Total liquidity','$'+fmt(list.reduce((a,p)=>a+(num(p.liquidity_usd)||0),0),0)],['Red flags',list.reduce((a,p)=>a+(p.shield?.flags?.length||0),0)]];
 $('stats').innerHTML=stats.map(x=>`<div class="stat"><b>${esc(x[1])}</b><span>${esc(x[0])}</span></div>`).join('');
 $('cards').innerHTML=list.map(p=>{const s=p.shield||{score:0,label:'Danger',flags:[],parts:{}};const ch=num(p.price_change_24h)||0;const idx=pools.indexOf(p);
 return `<article class="card"><div class="score ${esc(s.label)}">${esc(s.score)}<br><small>${esc(s.label)}</small></div>
 <h3>${esc(p.symbol||'?')}</h3><div class="muted">${esc(p.name||'')} · ${esc(p.dex||'DEX')}</div><div class="mint">${esc(p.mint||'')}</div>
 <div class="kv"><div>Price<b>${money(p.price_usd)}</b></div><div>Price in naira<b>${naira(p.price_usd)}</b></div>
 <div>24h<b class="${ch>=0?'up':'down'}">${ch>=0?'+':''}${fmt(ch,1)}%</b></div><div>Liquidity<b>$${fmt(p.liquidity_usd,0)}</b></div>
 <div>24h volume<b>$${fmt(p.volume_24h_usd,0)}</b></div><div>Market cap<b>$${fmt(p.market_cap_usd,0)}</b></div>
 <div>Pool age<b>${(s.age_hours||0)>=24?fmt(s.age_hours/24,1)+' days':fmt(s.age_hours,1)+' hrs'}</b></div><div>Trades 24h<b>${fmt(p.txns_24h,0)}</b></div></div>
 ${breakdown(s)}
 ${s.flags?.length?`<ul class="flags">${s.flags.map(f=>`<li>${esc(f)}</li>`).join('')}</ul>`:'<p class="up">No major heuristic flags.</p>'}
 <div class="row"><button data-act="watch" data-i="${idx}">${watch.includes(p.mint)?'★ Watching':'☆ Watch'}</button>
 <button data-act="post" data-i="${idx}">𝕏 Draft post</button><button data-act="copy" data-i="${idx}">Copy mint</button><button data-act="auth" data-i="${idx}">Authority check</button></div>
 <div class="auth" id="auth-${idx}" hidden></div></article>`}).join('')||'<p>No pools match. Try clearing search/filter.</p>';
 const watched=watch.map(m=>pools.find(p=>p.mint===m)).filter(Boolean);
 $('watch').innerHTML=watch.length?(watched.map(p=>`<div class="watchitem"><span><b>${esc(p.symbol)}</b> · Shield ${esc(p.shield.score)}/100 · ${naira(p.price_usd)}</span><span class="mint">${esc(p.mint)}</span></div>`).join('')||watch.map(m=>`<div class="mint">${esc(m)}</div>`).join('')):'Star a token to watch it here (saved in your browser).'}
async function copyText(t,msg){try{await navigator.clipboard.writeText(t);toast(msg)}catch{toast('Copy failed — select and copy manually.')}}
$('cards').addEventListener('click',async e=>{const b=e.target.closest('button[data-act]');if(!b)return;const p=pools[Number(b.dataset.i)];if(!p)return;
 if(b.dataset.act==='watch'){watch=watch.includes(p.mint)?watch.filter(x=>x!==p.mint):[...watch,p.mint];localStorage.setItem('nairaWatch',JSON.stringify(watch));render();toast(watch.includes(p.mint)?'Added to watchlist':'Removed from watchlist')}
 if(b.dataset.act==='copy')copyText(String(p.mint||''),'Mint copied — verify against official sources.');
 if(b.dataset.act==='post'){const s=p.shield;copyText(`${p.symbol} on Solana — NairaLens check 🇳🇬\nPrice: ${money(p.price_usd)} (${naira(p.price_usd)})\nLiquidity: $${fmt(p.liquidity_usd,0)} · 24h: ${fmt(p.price_change_24h,1)}%\nShield Score: ${s.score}/100 (${s.label})${s.flags?.length?'\n⚠ '+s.flags[0]:''}\nVerify the mint. DYOR, not financial advice.`,'Draft copied for X — check facts before posting.')}
 if(b.dataset.act==='auth'){const box=$('auth-'+b.dataset.i);box.hidden=false;box.textContent='Checking mint/freeze authority on Solana RPC…';
  try{const d=await fetchJson('/api/mint?address='+encodeURIComponent(p.mint));
  box.innerHTML=d.found?`Mint authority: <b>${d.mint_revoked?'REVOKED ✅':esc(d.mint_authority)+' ⚠'}</b><br>Freeze authority: <b>${d.freeze_revoked?'REVOKED ✅':esc(d.freeze_authority)+' ⚠'}</b><br>Decimals: ${esc(d.decimals)}<br><span class="muted">${esc(d.note)}</span>`:'Mint account not found on mainnet.';
  }catch(err){box.textContent='Check failed: '+err.message}}});
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('active'));b.classList.add('active');kind=b.dataset.kind;load()});
$('search').oninput=render;$('filter').onchange=render;$('sort').onchange=render;
$('refresh').onclick=async()=>{await loadFx();load()};
$('checkWallet').onclick=async()=>{const a=$('wallet').value.trim();$('walletOut').textContent='Checking public RPC…';
 try{const d=await fetchJson('/api/wallet?address='+encodeURIComponent(a));
 $('walletOut').innerHTML=`<p><b>${fmt(d.sol,6)} SOL</b> ${solNgn?'≈ ₦'+fmt(d.sol*solNgn,0):''} · ${esc(d.token_count)} token accounts with balance</p><pre>${esc((d.tokens||[]).map(t=>t.mint+'  '+t.amount).join('\n')||'No SPL token balances found.')}</pre><p class="muted">${esc(d.note)}</p>`;
 }catch(e){$('walletOut').innerHTML='<p class="down">'+esc(e.message)+'</p>'}};
loadFx().then(load);
