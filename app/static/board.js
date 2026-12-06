(()=>{const cols=[...document.querySelectorAll(".col")],$=id=>document.getElementById(id),toast=$("toast");let drag=null,tt;
const say=(id,bad)=>{toast.textContent=$("msg-"+id).textContent;toast.className="toast show"+(bad?" bad":"");clearTimeout(tt);tt=setTimeout(()=>toast.className="toast",1800)};
const recount=()=>cols.forEach(c=>c.querySelector(".cnt").textContent=c.querySelectorAll(".kc").length);
async function move(card,col){card.classList.remove("dragging");cols.forEach(c=>c.classList.remove("over"));const from=card.parentElement,st=col.dataset.status;if(from===col.querySelector(".kc-list"))return;
 col.querySelector(".kc-list").appendChild(card);card.querySelector(".mv").value=st;card.classList.add("landed");recount();
 let r;try{r=await fetch(card.dataset.move,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded","X-CSRF-Token":document.querySelector("meta[name=csrf-token]").content},body:"status="+encodeURIComponent(st)})}catch(e){r={ok:false}}
 if(!r.ok){from.appendChild(card);card.querySelector(".mv").value=from.parentElement.dataset.status;recount();say(r.status===403?"denied":"error",1);return}
 const d=await r.json();card.querySelector(".bar i").style.width=d.progress+"%";card.querySelector(".pct").textContent=d.progress+"%";card.classList.toggle("done",st==="Completed");say("saved");
 setTimeout(()=>card.classList.remove("landed"),400)}
document.querySelectorAll(".kc").forEach(k=>{k.addEventListener("dragstart",e=>{drag=k;k.classList.add("dragging");e.dataTransfer.effectAllowed="move";e.dataTransfer.setData("text/plain","")});
 k.addEventListener("dragend",()=>{k.classList.remove("dragging");cols.forEach(c=>c.classList.remove("over"))});
 const s=k.querySelector(".mv");if(s)s.addEventListener("change",()=>move(k,cols.find(c=>c.dataset.status===s.value)))});
cols.forEach(c=>{c.addEventListener("dragover",e=>{if(drag){e.preventDefault();c.classList.add("over")}});c.addEventListener("dragleave",e=>{if(!c.contains(e.relatedTarget))c.classList.remove("over")});
 c.addEventListener("drop",e=>{e.preventDefault();c.classList.remove("over");if(drag)move(drag,c);drag=null})});
$("only-mine").addEventListener("change",e=>document.querySelectorAll(".kc").forEach(k=>k.hidden=e.target.checked&&k.dataset.mine==="0"));})();
