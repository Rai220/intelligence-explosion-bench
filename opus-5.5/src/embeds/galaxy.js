// Finale: a burst from one point settles into a rotating spiral galaxy
var T0=-1,last=0,P=[],S=[],N=3200;
function gs(){return (Math.random()+Math.random()+Math.random()-1.5)*1.15;}
window.onfit=function(){
  P=[];
  for(var i=0;i < N;i++){
    var arm=i%2,core=Math.random() < 0.2;
    var r=core?Math.pow(Math.random(),2)*0.16:0.06+Math.pow(Math.random(),1.4)*0.94;
    var ang=arm*Math.PI+Math.log(r*12+1)*2.35+gs()*(core?1.2:0.42);
    var ty=Math.random() < 0.045?2:(r < 0.17?0:1);
    P.push({r:r,a:ang,e:rnd(0.92,1.08),t:ty,b:Math.random()});
  }
  S=[];for(i=0;i < 300;i++)S.push([Math.random()*W,Math.random()*H,Math.random()*1.3+0.3,Math.random()*6.28]);
};
var CL=["255,228,196","150,175,255","255,120,96"];
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0){T0=t;last=t;}
  var el=(t-T0)/1000,i;
  var X=W*0.69,Y=H*0.47,Rg=Math.min(W,H)*0.5,phi=-0.32,cp=Math.cos(phi),spn=Math.sin(phi);
  var q=Math.min(1,el/3.4);q=1-Math.pow(1-q,3);
  g.globalCompositeOperation="source-over";
  g.fillStyle="rgba(7,7,13,0.34)";g.fillRect(0,0,W,H);
  for(i=0;i < S.length;i++){var s=S[i];g.fillStyle="rgba(243,239,231,"+(0.2+0.15*Math.sin(t/1600+s[3])).toFixed(3)+")";g.fillRect(s[0],s[1],s[2],s[2]);}
  var B=[];for(i=0;i < 9;i++)B.push(new Path2D());
  for(i=0;i < N;i++){
    var p=P[i],w=0.16*Math.pow(0.22/(p.r+0.05),0.75);
    var th=p.a+w*el+(1-q)*2.2,rr=p.r*q*p.e*Rg;
    var dx=Math.cos(th)*rr,dy=Math.sin(th)*rr*0.42;
    var x=X+dx*cp-dy*spn,y=Y+dx*spn+dy*cp;
    var lv=p.b < 0.5?0:(p.b < 0.85?1:2),sz=p.t===1?1.6+lv*0.5:2+lv*0.6;
    B[p.t*3+lv].rect(x-sz/2,y-sz/2,sz,sz);
  }
  g.globalCompositeOperation="lighter";
  for(var k=0;k < 3;k++)for(var l=0;l < 3;l++){g.fillStyle="rgba("+CL[k]+","+(0.35+0.3*l).toFixed(2)+")";g.fill(B[k*3+l]);}
  var cg=g.createRadialGradient(X,Y,0,X,Y,Rg*0.32);
  cg.addColorStop(0,"rgba(255,244,228,"+(0.85*q).toFixed(3)+")");cg.addColorStop(0.3,"rgba(255,170,110,"+(0.25*q).toFixed(3)+")");cg.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=cg;g.beginPath();g.arc(X,Y,Rg*0.32,0,6.2832);g.fill();
  if(el < 3){
    var u=el/3,R=u*Rg*1.5;
    g.strokeStyle="rgba(255,170,120,"+(0.5*(1-u)).toFixed(3)+")";g.lineWidth=2+8*(1-u);
    g.beginPath();g.ellipse(X,Y,R,R*0.5,phi,0,6.2832);g.stroke();
    var fl=g.createRadialGradient(X,Y,0,X,Y,Rg*0.5);
    fl.addColorStop(0,"rgba(255,250,240,"+(0.9*(1-u)).toFixed(3)+")");fl.addColorStop(1,"rgba(255,250,240,0)");
    g.fillStyle=fl;g.beginPath();g.arc(X,Y,Rg*0.5,0,6.2832);g.fill();
  }
  g.globalCompositeOperation="source-over";
}
fit();requestAnimationFrame(loop);
