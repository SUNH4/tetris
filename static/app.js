const COLORS={I:'#61dfd2',O:'#f2d66d',T:'#b5a3ed',S:'#89d99c',Z:'#ed7790',J:'#79a6ef',L:'#efa66e'};
const SIZE=30;
const canvas=document.querySelector('#board'),ctx=canvas.getContext('2d');
const preview=document.querySelector('#next'),pctx=preview.getContext('2d');
const $=id=>document.getElementById(id);
const ui={score:$('score'),best:$('best'),level:$('level'),lines:$('lines'),state:$('state-label'),screen:$('screen'),index:$('screen-index'),title:$('screen-title'),message:$('screen-message'),button:$('screen-button'),hint:$('screen-hint'),nextType:$('next-type')};
let data=null, running=false, paused=false, lastTime=0, dropClock=0, raf=0, pending=null, lastActionAt=0;

async function api(action, params={}){
  const response=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,...params})});
  if(!response.ok)throw new Error(`Server ${response.status}`);
  data=await response.json();render();return data;
}
function setScreen(kind){
  ui.screen.classList.remove('hidden');
  if(kind==='start'){ui.index.textContent='READY / 01';ui.title.innerHTML='Make<br><em>your move.</em>';ui.message.textContent='첫 번째 블록을 내려놓아 보세요.';ui.button.innerHTML='게임 시작 <span>↗</span>';ui.hint.textContent='ENTER TO BEGIN';ui.state.textContent='IDLE';}
  if(kind==='paused'){ui.index.textContent='PAUSED / TAKE A BREATH';ui.title.innerHTML='잠시<br><em>쉬어가요.</em>';ui.message.textContent='준비되면 계속 플레이하세요.';ui.button.innerHTML='계속하기 <span>↗</span>';ui.hint.textContent='P OR ESC TO RESUME';ui.state.textContent='PAUSED';}
  if(kind==='game_over'){ui.index.textContent='SESSION COMPLETE';ui.title.innerHTML='One more<br><em>round?</em>';ui.message.textContent=`최종 점수 ${String(data.score).padStart(6,'0')} · ${data.lines}줄 클리어`;ui.button.innerHTML='다시 시작 <span>↗</span>';ui.hint.textContent='ENTER TO RESTART';ui.state.textContent='GAME OVER';}
}
async function start(){await api('start');running=true;paused=false;dropClock=0;lastTime=0;setScreen('playing');ui.screen.classList.add('hidden');cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);}
async function togglePause(){if(!data)return;if(data.state==='playing'){await api('pause');running=false;paused=true;cancelAnimationFrame(raf);setScreen('paused');}else if(data.state==='paused'){await api('pause');running=true;paused=false;lastTime=0;ui.screen.classList.add('hidden');ui.state.textContent='PLAYING';raf=requestAnimationFrame(loop);}}
function render(){
  if(!data)return;
  ui.score.textContent=String(data.score).padStart(6,'0');ui.lines.textContent=String(data.lines).padStart(2,'0');ui.level.textContent=String(data.level).padStart(2,'0');
  const best=Math.max(Number(localStorage.getItem('fall-form-best')||0),data.score);localStorage.setItem('fall-form-best',String(best));ui.best.textContent=String(best).padStart(6,'0');
  if(data.state==='game_over'&&running){running=false;cancelAnimationFrame(raf);setScreen('game_over');}
  draw();drawNext();
}
function cell(context,x,y,color,size,alpha=1){if(y<0)return;context.globalAlpha=alpha;context.fillStyle=color;context.beginPath();context.roundRect(x*size+2,y*size+2,size-4,size-4,4);context.fill();context.fillStyle='#ffffff26';context.beginPath();context.roundRect(x*size+5,y*size+4,size-10,3,1);context.fill();context.globalAlpha=1;}
function draw(){
  if(!data)return;
  ctx.clearRect(0,0,300,600);ctx.fillStyle='#0a0e17';ctx.fillRect(0,0,300,600);ctx.strokeStyle='#ffffff09';ctx.lineWidth=1;
  for(let x=0;x<=10;x++){ctx.beginPath();ctx.moveTo(x*SIZE+.5,0);ctx.lineTo(x*SIZE+.5,600);ctx.stroke();}for(let y=0;y<=20;y++){ctx.beginPath();ctx.moveTo(0,y*SIZE+.5);ctx.lineTo(300,y*SIZE+.5);ctx.stroke();}
  data.board.forEach((row,y)=>row.forEach((kind,x)=>{if(kind)cell(ctx,x,y,COLORS[kind]||'#89919a',SIZE);}));
  const piece=data.active;if(!piece)return;
  let ghostY=piece.y;while(!collides(piece,0,ghostY-piece.y+1))ghostY++;
  piece.cells.forEach(([x,y])=>cell(ctx,piece.x+x,ghostY+y,COLORS[piece.kind],SIZE,.18));piece.cells.forEach(([x,y])=>cell(ctx,piece.x+x,piece.y+y,COLORS[piece.kind],SIZE));
}
function collides(piece,dx,dy){return piece.cells.some(([x,y])=>{const px=piece.x+x+dx,py=piece.y+y+dy;return px<0||px>=10||py>=20||(py>=0&&data.board[py][px]);});}
function drawNext(){pctx.clearRect(0,0,preview.width,preview.height);const kind=data?.next;if(!kind)return;ui.nextType.textContent=kind+' / 07';const map={I:[[0,1],[1,1],[2,1],[3,1]],O:[[0,0],[1,0],[0,1],[1,1]],T:[[1,0],[0,1],[1,1],[2,1]],S:[[1,0],[2,0],[0,1],[1,1]],Z:[[0,0],[1,0],[1,1],[2,1]],J:[[0,0],[0,1],[1,1],[2,1]],L:[[2,0],[0,1],[1,1],[2,1]]};const cells=map[kind],minX=Math.min(...cells.map(c=>c[0])),minY=Math.min(...cells.map(c=>c[1])),maxX=Math.max(...cells.map(c=>c[0])),maxY=Math.max(...cells.map(c=>c[1])),s=24,ox=(176-(maxX-minX+1)*s)/2,oy=(130-(maxY-minY+1)*s)/2;for(const [x,y] of cells){pctx.fillStyle=COLORS[kind];pctx.beginPath();pctx.roundRect(ox+(x-minX)*s+2,oy+(y-minY)*s+2,s-4,s-4,4);pctx.fill();pctx.fillStyle='#ffffff26';pctx.fillRect(ox+(x-minX)*s+5,oy+(y-minY)*s+4,s-10,3);}}
async function loop(time){if(!running||paused)return;if(!lastTime)lastTime=time;dropClock+=time-lastTime;lastTime=time;if(dropClock>=data.drop_interval){dropClock=0;await schedule('tick');}if(running)raf=requestAnimationFrame(loop);}
function schedule(action,params={}){pending=(pending||Promise.resolve()).then(()=>api(action,params)).catch(error=>{console.error(error);ui.state.textContent='OFFLINE';setScreen('start');});return pending;}
async function handleAction(action){if(!data||data.state!=='playing')return;if(action==='left')return schedule('move',{dx:-1});if(action==='right')return schedule('move',{dx:1});if(action==='down')return schedule('soft_drop');if(action==='rotate')return schedule('rotate');if(action==='drop')return schedule('drop');}
ui.button.addEventListener('click',()=>data?.state==='paused'?togglePause():start());
document.addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(['arrowleft','arrowright','arrowup','arrowdown',' ','escape'].includes(k))e.preventDefault();if(k==='enter'){if(data?.state==='paused')togglePause();else if(!running)start();return;}if(k==='p'||k==='escape'){togglePause();return;}if(!running||paused)return;if(k==='arrowleft'||k==='a')handleAction('left');else if(k==='arrowright'||k==='d')handleAction('right');else if(k==='arrowup'||k==='w'||k==='x')handleAction('rotate');else if(k==='arrowdown'||k==='s')handleAction('down');else if(k===' ')handleAction('drop');});
document.querySelectorAll('.touch-controls button').forEach(button=>button.addEventListener('click',()=>{if(!running){start();return;}handleAction(({left:'left',right:'right',rotate:'rotate',down:'down',drop:'drop'})[button.dataset.action]);}));
async function init(){ui.best.textContent=String(Number(localStorage.getItem('fall-form-best')||0)).padStart(6,'0');const response=await fetch('/api/state');data=await response.json();render();setScreen('start');}
init().catch(error=>{console.error(error);ui.state.textContent='OFFLINE';});
