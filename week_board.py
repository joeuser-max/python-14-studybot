"""Streamlit Components V2 雙向拖放七日課表（不依賴 FullCalendar）。"""
import json
import streamlit as st

HTML = """
<div class="wb">
  <aside class="deck"><header><strong>待排任務</strong><small class="count"></small></header>
    <small>拖曳卡片至行事曆，放開即吸附半小時格；也可點卡片、再點時段。右側／底部把手調整 30 分鐘。</small>
    <section class="cards"></section>
    <div class="deck-nav"><button type="button" class="deck-prev">上一批任務</button><button type="button" class="deck-next">下一批任務</button></div>
    <button class="autofill">一鍵安排剩餘任務</button>
    <div class="preference-controls">
      <button class="pref-clear" type="button">清除全部綠色偏好</button>
      <button class="pref-cancel" type="button">保留偏好，暫不排程</button>
    </div>
    <small class="pref-hint">點一鍵安排後，在空白格點選或拖曳畫綠，再確認排入。</small>
  </aside>
  <main class="board"><header><strong>未來七日 · 16 節</strong><small>T+0 至 T+6，沒有過去日期</small></header>
    <div class="selection-hint" role="status" aria-live="polite"></div>
    <div class="board-alert" role="alert" aria-live="polite"></div>
    <div class="matrix"></div>
    <footer>紅：固定課程　黃：外部活動　藍：一般任務　紫：AI 筆記任務　綠：偏好時段（不是硬限制）</footer>
  </main>
</div>
"""

CSS = """
*{box-sizing:border-box} .wb{width:100%;display:grid;grid-template-columns:225px minmax(0,1fr);
gap:12px;font-family:inherit;color:#24334a}
.deck,.board{border:1px solid #d8e0eb;border-radius:10px;background:#fff;padding:9px;min-width:0}
.deck header,.board header{display:flex;justify-content:space-between;gap:6px;align-items:center;font-size:14px;margin-bottom:8px}
.deck small,.board small,.board footer{font-size:10px;color:#63758e;line-height:1.5;display:block}
.cards{margin-top:10px;min-height:50px;display:flex;flex-direction:column;gap:7px}
.card{background:#e8f0ff;border:1px solid #99b6f7;border-radius:7px;min-height:49px;
font-size:10px;color:#17458e;padding:6px;cursor:grab;max-width:100%;
display:flex;align-items:center;justify-content:space-between;gap:4px;overflow:hidden}
.card.selected{outline:2px solid #3166cc}
.card.ai{background:#efe3ff;border-color:#aa86dd;color:#592b8a}
.card.ai.selected{outline-color:#8356c4}
.card .info{overflow:hidden;white-space:nowrap;min-width:0}
.card .title{font-weight:bold;overflow:hidden;text-overflow:ellipsis}
.card .grip{min-width:10px;height:27px;cursor:ew-resize;touch-action:none;
border-left:2px dashed #577fca;border-right:2px dashed #577fca}
.autofill{width:100%;background:#265ec7;color:white;border:0;border-radius:7px;
padding:9px;margin:10px 0 4px;font-size:12px;font-weight:bold;cursor:pointer}
.preference-controls{display:flex;flex-direction:column;gap:4px}
.pref-clear,.pref-cancel{border:1px solid #8da2b8;border-radius:5px;padding:6px;
background:#fff;color:#31455e;cursor:pointer;font-size:11px;display:none}
.pref-hint{display:block;margin-top:4px}
.matrix{display:grid;grid-template-columns:52px repeat(7,minmax(0,1fr));
grid-template-rows:37px repeat(32,26px);border-top:1px solid #dbe1e9;
border-left:1px solid #dbe1e9;position:relative}
.matrix>div{min-width:0;border-right:1px solid #dbe1e9;border-bottom:1px solid #dbe1e9}
.hdr{background:#f1f5fa;text-align:center;font-weight:700;font-size:10px;
display:flex;align-items:center;justify-content:center;flex-direction:column}
.hdr.today{background:#dae8ff;color:#1b51a8}
.period{background:#f7f9fc;display:flex;align-items:center;justify-content:center;
gap:4px;font-size:10px}
.period b{font-size:12px}
.cell{background:#fff;cursor:copy;touch-action:pan-x pan-y}
.cell.preferred{background:#b9e4ce;box-shadow:inset 0 0 0 1px #23845b}
.cell.paintable{cursor:crosshair}
.cell.past{background:#eff1f4;cursor:not-allowed}
.cell.over{background:#d6e8ff}
.cell.over-conflict{background:#ffcdd2!important;box-shadow:inset 0 0 0 2px #c94352}
.cell.busy{cursor:not-allowed}
.board-alert{margin-top:6px;color:#a12635;font-size:12px;font-weight:600;min-height:0}
.event.study.ai{background:#ead9fc;color:#542a83;border-color:#8356c4}
.event .resize-handle{position:absolute;z-index:8;left:25%;right:25%;bottom:0;
height:7px;border-radius:5px;background:rgba(45,77,126,.38);cursor:ns-resize;touch-action:none}
.event.study.ai .resize-handle{background:#8356c4}
.event{position:relative;z-index:3;border-radius:4px;margin:1px;padding:3px;
font-size:10px;line-height:1.2;overflow:hidden;word-break:break-word;
border-left:3px solid;min-height:0}
.event.course{background:#ffe1e7;color:#8a2740;border-color:#c94352;pointer-events:none}
.event.external{background:#fff1d4;color:#7a5219;border-color:#c88a21;cursor:pointer}
.event.study{background:#dce8ff;color:#19489e;border-color:#3166cc;cursor:grab}
.event button{background:none;border:0;color:inherit;float:right;padding:0 2px;cursor:pointer}
.board footer{margin-top:8px}
@media(max-width:900px){.wb{grid-template-columns:165px minmax(0,1fr);gap:5px}
.deck,.board{padding:5px}.matrix{grid-template-columns:40px repeat(7,minmax(0,1fr))}
.event{font-size:9px}} @media(max-width:700px){.wb{display:block}.deck{margin-bottom:10px}
.cards{flex-direction:row;flex-wrap:wrap;max-height:210px;overflow-y:auto;overscroll-behavior:contain}.board{overflow-x:auto}.matrix{min-width:650px;grid-template-rows:37px repeat(32,32px)}}
.card,.event.study{touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.card{min-width:49%;min-height:54px}.card .grip{min-width:16px;height:32px}
.event .resize-handle{height:10px}.wb.drag-active{cursor:grabbing}.drag-source{opacity:.55}
.selection-hint{position:sticky;left:0;top:0;z-index:12;font-size:12px;color:#2453a5;background:#eef5ff;border-radius:6px;padding:5px 7px;margin:4px 0;min-height:28px;visibility:hidden;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.selection-hint.active{visibility:visible}.drop-preview{z-index:9;pointer-events:none;border:2px dashed #3166cc!important;border-radius:5px;background:#d4e5ffb8;overflow:hidden;font-size:11px;color:#173c7f;padding:3px;line-height:1.2}
.drop-preview.invalid{border-color:#c94352!important;background:#ffcdd2c9;color:#8b1c32}
.deck-nav{display:none;gap:6px;margin-top:5px}.deck-nav button{flex:1;border:1px solid #94a3b8;border-radius:5px;padding:5px;background:white;color:#24334a;font-size:11px}@media(max-width:700px){.deck-nav{display:flex}}
.wb.drag-active .matrix{cursor:grabbing}.event.study.selected{outline:2px solid #3166cc;outline-offset:-1px}
@media(max-width:700px){.card{min-width:49%}.card .info{white-space:normal}.event .resize-handle{height:12px}.selection-hint{max-width:calc(100vw - 65px)}}
"""

JS = r"""
export default function(component) {
  const {data,parentElement,setTriggerValue}=component;
  const root=parentElement.querySelector(".wb");
  const matrix=root.querySelector(".matrix");
  const deck=root.querySelector(".cards");
  // 元件在 Streamlit 重新執行時可能重用同一個 shadow DOM。
  // 每次繪製前清空舊格與卡片，避免行事曆格子越刷越多。
  matrix.replaceChildren();
  deck.replaceChildren();
  const days=data.days||[], periods=data.periods||[], tasks=data.tasks||[];
  let selected=null, active=null, frame=0, preview=null, previewKey="";
  const errorBox=root.querySelector(".board-alert");
  errorBox.textContent=data.error||"";
  const showError=(message)=>{errorBox.textContent=message;};
  const minutesLabel=(min)=>min%60===0?(min/60)+" 節":min+" 分鐘";
  const preferenceMode=Boolean(data.preference_mode);
  const preferenceSet=new Set((data.preferences||[]).map(p=>p.date+"|"+p.period));
  let painting=false,paintDesired=true,paintMap=new Map();
  const send=(v)=>setTriggerValue("action",JSON.stringify({...v,nonce:Date.now()+"-"+Math.random()}));
  const cell=(cls,txt)=>{const el=document.createElement("div");el.className=cls;el.textContent=String(txt||"");return el;};
  const pos=(el,col,row,span=1)=>{el.style.gridColumn=String(col);el.style.gridRow=row+" / span "+span;matrix.append(el);};
  // Resolve targets from actual rendered cell geometry, not HTML5 drop events
  // or document.elementFromPoint(), which can return a shadow host.
  const hint=root.querySelector(".selection-hint");
  const gridCells=[];
  const timeOf=(c)=>c.dataset.date+"T"+c.dataset.clock+":00+08:00";
  const taskById=(id)=>[...tasks,...(data.scheduled||[])].find(t=>t.task_id===id);
  const boardRect=()=>root.querySelector(".board").getBoundingClientRect();
  function targetAt(x,y){
    const b=boardRect();
    if(x<b.left||x>b.right||y<b.top||y>b.bottom)return null;
    const first=gridCells[0];
    if(!first)return null;
    const r=first.getBoundingClientRect();
    if(r.width<=0||r.height<=0)return null;
    const col=Math.floor((x-r.left)/r.width),row=Math.floor((y-r.top)/r.height);
    if(col<0||col>=days.length||row<0||row>=periods.length*2)return null;
    return gridCells[row*days.length+col]||null;
  }
  function interval(c,minutes){
    const start=Date.parse(timeOf(c));return [start,start+minutes*60000];
  }
  const overlaps=(a,b,c,d)=>a<d&&c<b;
  function conflict(c,t){
    const [start,end]=interval(c,t.minutes);
    if(c.classList.contains("past")||start<=Date.parse(data.now_iso))return "不可排入過去時間";
    if(end>Date.parse(c.dataset.date+"T23:59:59+08:00")+1000)return "不能跨越午夜";
    const source=taskById(t.task_id)||{};
    const limit=source.deadline_at?Date.parse(source.deadline_at):source.deadline?Date.parse(source.deadline+"T23:59:59+08:00")+1000:Infinity;
    if(end>limit)return "超過任務期限";
    const weekday=(new Date(c.dataset.date+"T12:00:00+08:00").getUTCDay()+6)%7+1;
    for(const x of data.courses||[]){
      if(Number(x.weekday)===weekday&&overlaps(start,end,Date.parse(c.dataset.date+"T"+x.start+":00+08:00"),Date.parse(c.dataset.date+"T"+x.end+":00+08:00")))return "與固定課程衝突";
    }
    for(const x of data.external||[]){
      if(overlaps(start,end,Date.parse(x.start),Date.parse(x.end)))return "與外部行程衝突";
    }
    for(const x of data.scheduled||[]){
      if(x.task_id!==t.task_id&&overlaps(start,end,Date.parse(x.start),Date.parse(x.end)))return "與其他任務衝突";
    }
    return "";
  }
  function choose(t,source){
    selected=t;
    root.querySelectorAll(".card.selected,.event.study.selected").forEach(x=>x.classList.remove("selected"));
    if(source)source.classList.add("selected");
    hint.textContent="已選取："+(t.title||"任務")+" · "+t.minutes+" 分鐘；點選時間格即可安排。";
    hint.classList.add("active");
  }
  function clearChoice(){
    selected=null;hint.classList.remove("active");
    root.querySelectorAll(".card.selected,.event.study.selected").forEach(x=>x.classList.remove("selected"));
  }
  function commit(c,t){
    const reason=conflict(c,t);
    if(reason){showError(reason+"；原有安排保持不變。");return false;}
    clearChoice();send({type:"drop",task_id:t.task_id,date:c.dataset.date,period:c.dataset.period,
      blocks:Math.ceil(t.minutes/60),duration_minutes:t.minutes});return true;
  }
  function removePreview(){if(preview){preview.remove();preview=null;}previewKey="";}
  function drawPreview(c,t){
    const key=c?c.dataset.date+"|"+c.dataset.period+"|"+t.task_id+"|"+t.minutes:"";
    if(key===previewKey)return;
    removePreview();if(!c)return;previewKey=key;
    const reason=conflict(c,t);
    preview=cell("drop-preview"+(reason?" invalid":""),c.dataset.clock+" · "+t.minutes+" 分鐘"+(reason?" ｜"+reason:" ｜"+(t.title||"")));
    const col=days.findIndex(d=>d.date===c.dataset.date)+2;
    const row=Number(c.dataset.row);
    pos(preview,col,row,Math.min(t.minutes/30,34-row));
  }
  function scrollParents(node){
    const out=[];
    for(let p=node;p;){
      if(p.nodeType===1){
        const cs=getComputedStyle(p);
        if(/auto|scroll/.test(cs.overflowY)&&p.scrollHeight>p.clientHeight+1)out.push(p);
      }
      p=p.parentElement||(p.getRootNode&&p.getRootNode().host)||null;
    }
    if(document.scrollingElement&&!out.includes(document.scrollingElement))out.push(document.scrollingElement);
    return out;
  }
  function autoScroll(x,y){
    const board=root.querySelector(".board"),b=board.getBoundingClientRect();
    const edge=48;
    if(y>=b.top-12&&y<=b.bottom+12&&board.scrollWidth>board.clientWidth){
      const dx=x>b.right-edge?Math.min(18,(x-b.right+edge)*.35):x<b.left+edge?Math.max(-18,(x-b.left-edge)*.35):0;
      if(dx)board.scrollLeft+=dx;
    }
    for(const p of scrollParents(root)){
      const r=p===document.scrollingElement?{top:0,bottom:window.innerHeight}:p.getBoundingClientRect();
      const top=Math.max(0,r.top),bottom=Math.min(window.innerHeight,r.bottom);
      const dy=y<top+edge?Math.max(-20,(y-top-edge)*.35):y>bottom-edge?Math.min(20,(y-bottom+edge)*.35):0;
      if(dy){const before=p.scrollTop;p.scrollTop+=dy;if(p.scrollTop!==before)break;}
    }
  }
  function loop(){
    if(!active||!active.moved||!root.isConnected||!active.source.isConnected){frame=0;return;}
    autoScroll(active.x,active.y);
    drawPreview(targetAt(active.x,active.y),active.task);
    frame=requestAnimationFrame(loop);
  }
  function finish(e,cancelled){
    if(!active||e.pointerId!==active.id)return;
    const a=active;active=null;
    if(frame)cancelAnimationFrame(frame);frame=0;
    a.source.classList.remove("drag-source");root.classList.remove("drag-active");removePreview();
    if(a.source.hasPointerCapture(e.pointerId))a.source.releasePointerCapture(e.pointerId);
    if(cancelled){clearChoice();return;}
    if(!a.moved){choose(a.task,a.source);return;}
    const c=targetAt(e.clientX,e.clientY);
    if(c){if(!commit(c,a.task))choose(a.task,a.source);}
    else choose(a.task,a.source);
  }
  function bindDrag(source,task){
    source.draggable=false;
    source.tabIndex=0;source.setAttribute("role","button");
    source.onkeydown=e=>{if(e.target===source&&(e.key==="Enter"||e.key===" ")){e.preventDefault();choose(task(),source);}};
    source.onpointerdown=e=>{
      if(preferenceMode||active||!e.isPrimary||e.button!==0||e.target.closest(".grip,.resize-handle,button"))return;
      e.preventDefault();
      active={id:e.pointerId,x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,task:task(),source,moved:false};
      source.setPointerCapture(e.pointerId);
    };
    source.onpointermove=e=>{
      if(!active||active.id!==e.pointerId||active.source!==source)return;
      active.x=e.clientX;active.y=e.clientY;
      if(!active.moved&&Math.hypot(e.clientX-active.x0,e.clientY-active.y0)>=6){
        active.moved=true;choose(active.task,source);source.classList.add("drag-source");root.classList.add("drag-active");
        frame=requestAnimationFrame(loop);
      }
      if(active.moved)drawPreview(targetAt(e.clientX,e.clientY),active.task);
    };
    source.onpointerup=e=>finish(e,false);
    source.onpointercancel=e=>finish(e,true);
    source.onlostpointercapture=e=>finish(e,true);
  }
  // Clear any transient state left by a Streamlit component rerender.
  root.classList.remove("drag-active");hint.classList.remove("active");
  root.querySelector(".count").textContent=tasks.length+" 項";
  root.querySelector(".deck-prev").onclick=()=>deck.scrollBy({top:-160,behavior:"smooth"});
  root.querySelector(".deck-next").onclick=()=>deck.scrollBy({top:160,behavior:"smooth"});
  const fillButton=root.querySelector(".autofill");
  fillButton.textContent=preferenceMode?"確認偏好並一鍵安排":"一鍵安排：標記綠色偏好";
  fillButton.onclick=()=>send({type:preferenceMode?"fill":"pref_begin"});
  const clearButton=root.querySelector(".pref-clear");
  const cancelButton=root.querySelector(".pref-cancel");
  clearButton.style.display=preferenceMode?"block":"none";
  cancelButton.style.display=preferenceMode?"block":"none";
  clearButton.onclick=()=>send({type:"pref_clear"});
  cancelButton.onclick=()=>send({type:"pref_cancel"});
  root.querySelector(".pref-hint").textContent=preferenceMode
    ?"點選／拖曳空格標綠，再確認安排；其他空檔仍可後備使用。"
    :"只有準備一鍵安排時才進入畫筆；偏好會保留直到你修改或清除。";
  if(tasks.length===0)deck.append(cell("empty","目前沒有待排任務"));
  tasks.forEach(t=>{
    let minutes=Number(t.minutes)||Number(t.blocks||1)*60;
    let blocks=Math.ceil(minutes/60);
    const card=cell("card"+(t.is_ai?" ai":""),"");
    card.style.width=Math.min(100,42+minutes/60*14)+"%";
    const info=cell("info",""),title=cell("title",t.title),subtitle=cell("subtitle","");
    const update=()=>{blocks=Math.ceil(minutes/60);
      subtitle.textContent=t.subject+"｜"+minutesLabel(minutes)+"｜期限 "+(t.deadline_at||t.deadline);
      card.style.width=Math.min(100,42+minutes/60*14)+"%";};
    update();info.append(title,subtitle);
    const grip=cell("grip","");grip.title="橫向拖曳改變長度";
    card.append(info,grip);
    bindDrag(card,()=>({task_id:t.task_id,blocks,minutes,title:t.title}));
    grip.onpointerdown=(evt)=>{
      evt.stopPropagation();evt.preventDefault();const x=evt.clientX,old=minutes;
      grip.setPointerCapture(evt.pointerId);
      grip.onpointermove=(move)=>{minutes=Math.max(30,Math.min(240,old+Math.round((move.clientX-x)/18)*30));update();};
      grip.onpointerup=()=>{grip.onpointermove=null;grip.onpointerup=null;
        if(selected&&selected.task_id===t.task_id){selected.blocks=blocks;selected.minutes=minutes;}
        if(old!==minutes)send({type:"resize",task_id:t.task_id,blocks,minutes});};
    };
    grip.onpointercancel=()=>{grip.onpointermove=null;grip.onpointerup=null;};
    deck.append(card);
  });
  pos(cell("hdr","節次"),1,1);
  days.forEach((d,i)=>{
    const h=cell("hdr"+(d.date===data.today?" today":""),d.label);
    h.append(cell("",""+d.day_number));
    pos(h,i+2,1);
  });
  periods.forEach((p,k)=>{
    pos(cell("period",p.label+"  "+String(p.hour).padStart(2,"0")+":00"),1,k*2+2,2);
    days.forEach((d,i)=>{
     for(const half of [0,1]){
      const period=half?p.label+"+":p.label;
      const stamp=d.date+"T"+String(p.hour).padStart(2,"0")+":"+(half?"30":"00");
      const past=stamp<=data.now_iso.slice(0,16);
      const key=d.date+"|"+p.label;
      const c=cell("cell"+(past?" past":"")+
        (preferenceSet.has(key)?" preferred":"")+
        (preferenceMode&&!past?" paintable":""),"");
      c.title=d.date+" "+String(p.hour).padStart(2,"0")+":"+(half?"30":"00");
      c.dataset.date=d.date;c.dataset.period=period;c.dataset.clock=stamp.slice(11);c.dataset.row=String(k*2+2+half);
      c.onclick=()=>{if(!preferenceMode&&selected)commit(c,selected);};
      c.tabIndex=past?-1:0;c.setAttribute("role","button");c.setAttribute("aria-label",c.title);
      c.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();if(!preferenceMode&&selected)commit(c,selected);}};
      if(preferenceMode&&!past){
        c.style.touchAction="none";
        c.onpointerdown=(e)=>{
          if(e.button!==0&&e.pointerType!=="touch")return;
          e.preventDefault();c.setPointerCapture(e.pointerId);painting=true;paintMap=new Map();
          paintDesired=!preferenceSet.has(key);
          paintMap.set(key,{date:d.date,period:p.label});
          c.classList.toggle("preferred",paintDesired);
        };
      }
      pos(c,i+2,k*2+2+half);
      gridCells[(k*2+half)*days.length+i]=c;
     }
    });
  });
  root.onpointermove=null;root.onpointerup=null;root.onpointercancel=null;
  if(preferenceMode){
    root.onpointermove=(e)=>{
      if(!painting)return;
      const c=targetAt(e.clientX,e.clientY);
      if(c&&!c.classList.contains("paintable"))return;
      if(!c||!root.contains(c))return;
      const label=c.dataset.period.replace("+","");
      const key=c.dataset.date+"|"+label;
      paintMap.set(key,{date:c.dataset.date,period:label});
      c.classList.toggle("preferred",paintDesired);
    };
    root.onpointerup=()=>{
      if(!painting)return;
      painting=false;
      if(paintMap.size)send({type:"pref_paint",cells:[...paintMap.values()],enabled:paintDesired});
      paintMap=new Map();
    };
    root.onpointercancel=()=>{painting=false;paintMap=new Map();};
  }
  const event=(day,startHour,endHour,text,kind,meta={})=>{
    const idx=days.findIndex(d=>d.date===day);if(idx<0)return;
    const from=Math.max(8,Math.min(24,startHour)),to=Math.max(8,Math.min(24,endHour));
    if(to<=from)return;
    const el=cell("event "+kind+(meta.is_ai?" ai":""),text);el.title=text;
    if(kind==="study"){
      const btn=document.createElement("button");btn.textContent="×";btn.title="移回待排";btn.type="button";
      btn.onclick=(e)=>{e.stopPropagation();send({type:"unplace",task_id:meta.task_id});};
      el.prepend(btn);
      const handle=cell("resize-handle","");
      handle.title="直接拖動方塊底邊調整 30 分鐘";
      el.append(handle);
      handle.onpointerdown=(e)=>{
        e.stopPropagation();e.preventDefault();const y=e.clientY;
        const old=Number(meta.minutes)||Number(meta.blocks||1)*60;
        handle.setPointerCapture(e.pointerId);
        handle.onpointermove=(p)=>{
          const minutes=Math.max(30,Math.min(240,old+Math.round((p.clientY-y)/Math.max(1,matrix.querySelector(".cell").getBoundingClientRect().height))*30));
          el.style.gridRow=(Math.round((from-8)*2)+2)+" / span "+Math.max(1,minutes/30);
        };
        handle.onpointerup=(p)=>{
          const minutes=Math.max(30,Math.min(240,old+Math.round((p.clientY-y)/Math.max(1,matrix.querySelector(".cell").getBoundingClientRect().height))*30));
          handle.onpointermove=null;handle.onpointerup=null;
          if(minutes!==old)send({type:"resize_scheduled",task_id:meta.task_id,minutes});
        };
      };
      handle.onpointercancel=()=>{handle.onpointermove=null;handle.onpointerup=null;el.style.gridRow=(Math.round((from-8)*2)+2)+" / span "+Math.round((to-from)*2);};
      bindDrag(el,()=>({task_id:meta.task_id,minutes:Number(meta.minutes)||Number(meta.blocks||1)*60,title:text}));
    }
    if(kind==="external"){el.title="點擊編輯，變更前會再次確認";el.onclick=()=>{if(selected){showError("與外部行程衝突；原有安排保持不變。");return;}send({type:"external_edit",id:meta.id});};}
    pos(el,idx+2,Math.round((from-8)*2)+2,Math.round((to-from)*2));
  };
  (data.courses||[]).forEach(c=>{
    days.forEach(d=>{
      const weekday=(new Date(d.date+"T12:00:00").getDay()+6)%7+1;
      if(weekday!==Number(c.weekday))return;
      const start=Math.floor((Number(c.start.slice(0,2))+Number(c.start.slice(3,5))/60)*2)/2,end=Math.ceil((Number(c.end.slice(0,2))+Number(c.end.slice(3,5))/60)*2)/2;
      event(d.date,start,end,c.title,"course");
    });
  });
  (data.external||[]).forEach(e=>{
    const first=String(e.start).slice(0,10),last=String(e.end).slice(0,10);
    days.forEach(d=>{
      if(d.date<first||d.date>last)return;
      const begin=d.date===first?Number(e.start.slice(11,13)):8;
      const finish=d.date===last?Math.ceil(Number(e.end.slice(11,13))+Number(e.end.slice(14,16))/60):24;
      event(d.date,begin,finish,e.title,"external",e);
    });
  });
  (data.scheduled||[]).forEach(s=>event(s.day,s.hour,Math.min(24,s.hour+(Number(s.minutes)||60)/60),
    s.title+" · "+s.subject+"（"+(s.source==="manual"?"手排":"自動")+"）","study",s));
}
"""

BOARD = st.components.v2.component("classpulse_rolling_week",html=HTML,css=CSS,js=JS)


def render_week_board(payload: dict) -> dict | None:
    result = BOARD(data=payload,key="classpulse_week_board",on_action_change=lambda: None)
    value = result.action
    return json.loads(value) if value else None
