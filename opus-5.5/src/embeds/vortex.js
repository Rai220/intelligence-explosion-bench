// Act II: nested rings, each inner ring turning faster; particles spiral in
var T0=-1,last=0,P=[],NR=14;
function sp(p,init){p.r=init?rnd(12,560):rnd(470,600);p.a=Math.random()*6.2832;p.s=rnd(0.7,1.3);}
window.onfit=function(){P=[];for(var i=0;i < 760;i++){var p={};sp(p,true);P.push(p);}};
function mix(k){
  // k=1 inner (fire/white), k=0 outer (violet)
  var r,gg,b;
  if(k > 0.55){var u=(k-0.55)/0.45;r=255;gg=Math.round(91+120*u);b=Math.round(31+150*u);}
  else{var v=k/0.55;r=Math.round(122+133*v);gg=Math.round(92-1*v);b=Math.round(255-224*v);}
  return r+","+gg+","+b;
}
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0){T0=t;last=t;}
  var dt=Math.min(0.05,(t-last)/1000);last=t;
  var el=(t-T0)/1000,X=W*0.69,Y=H*0.5,sc=Math.min(W,H)/1080,i;
  g.globalCompositeOperation="source-over";
  g.fillStyle="rgba(7,7,13,0.3)";g.fillRect(0,0,W,H);
  g.globalCompositeOperation="lighter";
  for(i=0;i < NR;i++){
    var r=28*Math.pow(1.235,i)*sc,w=0.085*Math.pow(1.34,NR-1-i);
    var segs=5+i*2,ang=el*w,k=1-i/(NR-1);
    g.strokeStyle="rgba("+mix(k)+","+(0.22+0.6*k).toFixed(3)+")";
    g.lineWidth=1.2+2.4*k;
    g.beginPath();
    for(var s=0;s < segs;s++){
      var a0=ang+s*6.2832/segs;
      g.moveTo(X+Math.cos(a0)*r,Y+Math.sin(a0)*r);
      g.arc(X,Y,r,a0,a0+6.2832/segs*0.56);
    }
    g.stroke();
  }
  var b3=[new Path2D(),new Path2D(),new Path2D()];
  for(i=0;i < P.length;i++){
    var p=P[i];
    var ox=X+Math.cos(p.a)*p.r*sc,oy=Y+Math.sin(p.a)*p.r*sc;
    p.r-=(16+3200/(p.r+30))*0.22*p.s*dt;
    p.a+=1.25*Math.pow(200/(p.r+20),1.15)*p.s*dt;
    if(p.r < 8){sp(p,false);continue;}
    var nx=X+Math.cos(p.a)*p.r*sc,ny=Y+Math.sin(p.a)*p.r*sc;
    var bi=p.r < 120?0:(p.r < 300?1:2);
    b3[bi].moveTo(ox,oy);b3[bi].lineTo(nx,ny);
  }
  g.lineWidth=1.6;g.strokeStyle="rgba(255,236,220,0.85)";g.stroke(b3[0]);
  g.lineWidth=1.2;g.strokeStyle="rgba(255,120,60,0.6)";g.stroke(b3[1]);
  g.lineWidth=1;g.strokeStyle="rgba(130,110,255,0.45)";g.stroke(b3[2]);
  var gr=g.createRadialGradient(X,Y,0,X,Y,120*sc);
  gr.addColorStop(0,"rgba(255,248,240,0.95)");gr.addColorStop(0.25,"rgba(255,120,60,0.4)");gr.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=gr;g.beginPath();g.arc(X,Y,120*sc,0,6.2832);g.fill();
  g.globalCompositeOperation="source-over";
}
fit();requestAnimationFrame(loop);
