// A grid of model copies lights up; counter climbs from 1 to 1 000 000
var T0=-1,cells=[],order=[],cols=0,rows=0,pitch=18,sz=12,top0=236,lastC=-1;
window.onfit=function(){
  cols=Math.floor((W+pitch-sz)/pitch);rows=Math.floor((H-top0+pitch-sz)/pitch);
  var n=Math.max(0,cols*rows),i;cells=[];order=[];
  for(i=0;i < n;i++){cells.push({lit:-1,ph:Math.random()*6.2832,hot:Math.random() > 0.84});order.push(i);}
  for(i=n-1;i > 0;i--){var j=Math.floor(Math.random()*(i+1)),tmp=order[i];order[i]=order[j];order[j]=tmp;}
};
function fmt(n){var s=String(n),o="";while(s.length > 3){o=" "+s.slice(-3)+o;s=s.slice(0,-3);}return s+o;}
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0)T0=t;
  var el=(t-T0)/1000,CY=17,ph=el%CY,cyc=Math.floor(el/CY),i;
  if(cyc!==lastC){lastC=cyc;for(i=0;i < cells.length;i++)cells[i].lit=-1;}
  var tau=Math.min(1,ph/6.5);tau=tau*tau*(3-2*tau);
  var fade=ph > 15.8?Math.max(0,1-(ph-15.8)/1.2):1;
  var lit=Math.floor(tau*cells.length);
  for(i=0;i < lit;i++){var cc=cells[order[i]];if(cc.lit < 0)cc.lit=el;}
  g.clearRect(0,0,W,H);g.globalAlpha=fade;
  var val=Math.round(Math.pow(10,6*tau));
  g.textAlign="left";g.fillStyle="#F3EFE7";g.font="800 112px "+FONT;
  g.fillText(fmt(val),0,112);
  g.fillStyle="#BDB8CC";g.font="500 30px "+FONT;
  g.fillText("копий одной модели работают параллельно",2,170);
  var dim=new Path2D(),A=[],Bk=[],LV=6,q;
  for(q=0;q < LV;q++){A.push(new Path2D());Bk.push(new Path2D());}
  for(var r=0;r < rows;r++)for(var c=0;c < cols;c++){
    var id=r*cols+c,ce=cells[id],x=c*pitch,y=top0+r*pitch;
    if(ce.lit < 0){dim.rect(x,y,sz,sz);continue;}
    var age=el-ce.lit,fl=Math.max(0,1-age*2.2);
    var br=0.55+0.22*Math.sin(el*1.2+ce.ph)+0.45*fl;
    var lv=Math.max(0,Math.min(LV-1,Math.floor(br*LV)));
    (ce.hot?A:Bk)[lv].rect(x,y,sz,sz);
  }
  g.fillStyle="rgba(243,239,231,0.06)";g.fill(dim);
  for(q=0;q < LV;q++){
    var al=(0.3+0.7*(q+1)/LV).toFixed(3);
    g.fillStyle="rgba(255,91,31,"+al+")";g.fill(A[q]);
    g.fillStyle="rgba(243,239,231,"+(al*0.85).toFixed(3)+")";g.fill(Bk[q]);
  }
  g.globalAlpha=1;
}
fit();requestAnimationFrame(loop);
