// Act IV: a trunk forks into three futures that keep branching
var T0=-1,segs=[],lastC=-1,SPEED=240,COL=["255,91,31","243,239,231","76,195,255"],DMAX=7;
function grow(x,y,a,l,t0,d,c){
  segs.push({x:x,y:y,a:a,l:l,t0:t0,d:d,c:c});
  if(d >= DMAX)return;
  var ex=x+Math.cos(a)*l,ey=y+Math.sin(a)*l,nt=t0+l/SPEED,sp=rnd(0.26,0.48);
  var a1=Math.max(-1.35,Math.min(1.35,a-sp+rnd(-0.08,0.08))),a2=Math.max(-1.35,Math.min(1.35,a+sp+rnd(-0.08,0.08)));
  grow(ex,ey,a1,l*rnd(0.68,0.8),nt,d+1,c);
  grow(ex,ey,a2,l*rnd(0.68,0.8),nt,d+1,c);
}
function build(){
  segs=[];SPEED=W*0.13;
  var X=W*0.6,Y=H*0.5,L0=W*0.08,tr=L0*1.3;
  segs.push({x:X-tr,y:Y,a:0,l:tr,t0:0,d:0,c:1,trunk:1});
  var t1=tr/SPEED,A=[-0.66,0,0.66];
  for(var k=0;k < 3;k++)grow(X,Y,A[k]+rnd(-0.05,0.05),L0*1.05,t1,1,k);
}
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0)T0=t;
  var el=(t-T0)/1000,CY=10.5,ph=el%CY,cyc=Math.floor(el/CY),i;
  if(cyc!==lastC){lastC=cyc;build();}
  var fade=ph > 9.1?Math.max(0,1-(ph-9.1)/1.2):1;
  g.clearRect(0,0,W,H);g.globalAlpha=fade;
  var paths=[],tips=[new Path2D(),new Path2D(),new Path2D()],leaves=[new Path2D(),new Path2D(),new Path2D()];
  for(i=0;i <= 3*(DMAX+1);i++)paths.push(new Path2D());
  for(i=0;i < segs.length;i++){
    var s=segs[i];if(ph < s.t0)continue;
    var fr=Math.min(1,(ph-s.t0)/(s.l/SPEED)),ex=s.x+Math.cos(s.a)*s.l*fr,ey=s.y+Math.sin(s.a)*s.l*fr;
    var pi=s.trunk?3*(DMAX+1):s.c*(DMAX+1)+s.d;
    paths[pi].moveTo(s.x,s.y);paths[pi].lineTo(ex,ey);
    if(fr < 1){tips[s.c].moveTo(ex+7,ey);tips[s.c].arc(ex,ey,7,0,6.2832);}
    else if(s.d===DMAX){leaves[s.c].moveTo(ex+3.5,ey);leaves[s.c].arc(ex,ey,3.5,0,6.2832);}
  }
  g.lineCap="round";
  for(var c=0;c < 3;c++)for(var d=1;d <= DMAX;d++){
    var P=paths[c*(DMAX+1)+d];
    g.save();g.shadowColor="rgba("+COL[c]+",0.85)";g.shadowBlur=14;
    g.strokeStyle="rgba("+COL[c]+","+(0.95-0.07*d).toFixed(3)+")";g.lineWidth=Math.max(1,6*Math.pow(0.74,d-1));g.stroke(P);g.restore();
  }
  g.save();g.shadowColor="rgba(243,239,231,0.8)";g.shadowBlur=16;g.strokeStyle="rgba(243,239,231,0.95)";g.lineWidth=7;g.stroke(paths[3*(DMAX+1)]);g.restore();
  g.globalCompositeOperation="lighter";
  for(c=0;c < 3;c++){
    g.fillStyle="rgba("+COL[c]+",0.95)";g.save();g.shadowColor="rgba("+COL[c]+",1)";g.shadowBlur=22;g.fill(tips[c]);g.restore();
    g.fillStyle="rgba("+COL[c]+",0.8)";g.fill(leaves[c]);
  }
  var X=W*0.6,Y=H*0.5,gr=g.createRadialGradient(X,Y,0,X,Y,70);
  gr.addColorStop(0,"rgba(255,248,240,0.95)");gr.addColorStop(1,"rgba(255,248,240,0)");
  g.fillStyle=gr;g.beginPath();g.arc(X,Y,70,0,6.2832);g.fill();
  g.globalCompositeOperation="source-over";g.globalAlpha=1;
}
fit();requestAnimationFrame(loop);
