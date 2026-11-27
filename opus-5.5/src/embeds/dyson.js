// Dyson swarm assembling around a star; the star dims as panels capture its light
var T0=-1,PN=[],N=1400,S=[];
window.onfit=function(){
  PN=[];
  for(var i=0;i < N;i++){
    var th=Math.acos(rnd(-1,1)),ph=Math.random()*6.2832;
    var nx=Math.sin(th)*Math.cos(ph),ny=Math.sin(th)*Math.sin(ph),nz=Math.cos(th);
    var ax=Math.abs(nz) < 0.9?[0,0,1]:[1,0,0];
    var ux=ny*ax[2]-nz*ax[1],uy=nz*ax[0]-nx*ax[2],uz=nx*ax[1]-ny*ax[0],ul=Math.sqrt(ux*ux+uy*uy+uz*uz);
    ux/=ul;uy/=ul;uz/=ul;
    var vx=ny*uz-nz*uy,vy=nz*ux-nx*uz,vz=nx*uy-ny*ux;
    var r=rnd(1.8,3.0);
    PN.push({ux:ux,uy:uy,uz:uz,vx:vx,vy:vy,vz:vz,r:r,a:Math.random()*6.2832,w:0.55*Math.pow(1.8/r,1.5)});
  }
  S=[];for(i=0;i < 160;i++)S.push([Math.random()*W,Math.random()*H,Math.random()*1.2+0.3]);
};
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0)T0=t;
  var el=(t-T0)/1000,CY=18,ph=el%CY,i;
  var tau=Math.min(1,ph/11);tau=tau*tau*(3-2*tau);
  var vis=ph > 16.4?Math.max(0,1-(ph-16.4)/1.4):1;
  var n=Math.floor(N*tau*vis),f=n/N;
  var X=W*0.5,Y=H*0.45,Rs=Math.min(W,H)*0.095;
  g.clearRect(0,0,W,H);
  g.fillStyle="rgba(243,239,231,0.35)";
  for(i=0;i < S.length;i++)g.fillRect(S[i][0],S[i][1],S[i][2],S[i][2]);
  var ct=Math.cos(0.38),st=Math.sin(0.38);
  var backP=new Path2D(),frontP=new Path2D(),rimP=new Path2D();
  for(i=0;i < n;i++){
    var p=PN[i],a=p.a+p.w*el,ca=Math.cos(a),sa=Math.sin(a);
    var x=p.r*(ca*p.ux+sa*p.vx),y=p.r*(ca*p.uy+sa*p.vy),z=p.r*(ca*p.uz+sa*p.vz);
    var y2=y*ct-z*st,z2=y*st+z*ct;
    var sx=X+x*Rs,sy=Y+y2*Rs,sz=2.2+0.9*(z2+3)/6;
    if(z2 < 0)backP.rect(sx-sz/2,sy-sz/2,sz,sz);
    else{frontP.rect(sx-sz/2,sy-sz/2,sz,sz);rimP.rect(sx-sz/2-0.8,sy-sz/2-0.8,sz+1.6,sz+1.6);}
  }
  g.globalCompositeOperation="lighter";
  var ir=g.createRadialGradient(X,Y,Rs,X,Y,Rs*4.6);
  ir.addColorStop(0,"rgba(190,60,30,"+(0.35*f).toFixed(3)+")");ir.addColorStop(1,"rgba(190,60,30,0)");
  g.fillStyle=ir;g.beginPath();g.arc(X,Y,Rs*4.6,0,6.2832);g.fill();
  g.fillStyle="rgba(255,196,140,0.9)";g.fill(backP);
  var br=1-0.72*f;
  var cg=g.createRadialGradient(X,Y,0,X,Y,Rs*3.2);
  cg.addColorStop(0,"rgba(255,250,235,"+br.toFixed(3)+")");cg.addColorStop(0.3,"rgba(255,214,150,"+(0.85*br).toFixed(3)+")");
  cg.addColorStop(0.32,"rgba(255,150,70,"+(0.45*br).toFixed(3)+")");cg.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=cg;g.beginPath();g.arc(X,Y,Rs*3.2,0,6.2832);g.fill();
  g.fillStyle="rgba(255,140,80,0.22)";g.fill(rimP);
  g.globalCompositeOperation="source-over";
  g.fillStyle="rgba(14,10,18,0.96)";g.fill(frontP);
  g.textAlign="center";g.font="600 28px "+FONT;g.fillStyle="#F3EFE7";
  g.fillText("Рой Дайсона: перехвачено "+Math.round(f*100)+"% света",X,H-34);
}
fit();requestAnimationFrame(loop);
