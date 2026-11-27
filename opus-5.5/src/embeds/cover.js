// Singularity: particles spiral into a white-hot core; periodic shockwave
var N=2000,P=[],S=[],T0=-1,last=0,BK=12,cols=[];
for(var b=0;b < BK;b++){
  var k=b/(BK-1),r,gg,bb;
  if(k < 0.35){var u=k/0.35;r=122-46*u;gg=92+103*u;bb=255;}
  else if(k < 0.75){var u2=(k-0.35)/0.4;r=255;gg=91+79*u2;bb=31+29*u2;}
  else{var u3=(k-0.75)/0.25;r=255;gg=190+52*u3;bb=150+80*u3;}
  cols.push("rgba("+Math.round(r)+","+Math.round(gg)+","+Math.round(bb)+","+(0.42+0.55*k).toFixed(2)+")");
}
function spawn(p,init){
  var M=Math.max(W,H);
  p.r=init?30+Math.pow(Math.random(),0.8)*M*0.62:M*(0.5+Math.random()*0.25);
  p.a=Math.random()*6.2832;p.s=rnd(0.6,1.6);
}
window.onfit=function(){
  P=[];for(var i=0;i < N;i++){var p={};spawn(p,true);P.push(p);}
  S=[];for(i=0;i < 280;i++)S.push([Math.random()*W,Math.random()*H,Math.random()*1.3+0.3,Math.random()*6.28]);
};
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0){T0=t;last=t;}
  var dt=Math.min(0.05,(t-last)/1000);last=t;
  var X=W*0.70,Y=H*0.42,M=Math.max(W,H),tilt=0.34,i,p;
  g.globalCompositeOperation="source-over";
  g.fillStyle="rgba(7,7,13,0.24)";g.fillRect(0,0,W,H);
  for(i=0;i < S.length;i++){var s=S[i];g.fillStyle="rgba(243,239,231,"+(0.2+0.17*Math.sin(t/1500+s[3])).toFixed(3)+")";g.fillRect(s[0],s[1],s[2],s[2]);}
  g.globalCompositeOperation="lighter";
  var paths=[];for(var b=0;b < BK;b++)paths.push(new Path2D());
  for(i=0;i < N;i++){
    p=P[i];
    var ox=X+Math.cos(p.a)*p.r,oy=Y+Math.sin(p.a)*p.r*tilt;
    p.a+=0.5*Math.pow(240/(p.r+30),1.5)*p.s*dt;
    p.r-=(14+2400/(p.r+24))*0.4*p.s*dt;
    if(p.r < 12){spawn(p,false);continue;}
    var nx=X+Math.cos(p.a)*p.r,ny=Y+Math.sin(p.a)*p.r*tilt;
    var k=Math.max(0,Math.min(1,1-p.r/(M*0.45)));
    k=Math.pow(k,1.6);
    var bi=Math.round(k*(BK-1));
    paths[bi].moveTo(ox,oy);paths[bi].lineTo(nx,ny);
  }
  for(b=0;b < BK;b++){g.strokeStyle=cols[b];g.lineWidth=0.9+1.7*(b/(BK-1));g.stroke(paths[b]);}
  var pu=0.88+0.12*Math.sin(t/650);
  var rr=170*pu,gr=g.createRadialGradient(X,Y,0,X,Y,rr);
  gr.addColorStop(0,"rgba(255,250,242,1)");gr.addColorStop(0.1,"rgba(255,214,180,0.75)");
  gr.addColorStop(0.35,"rgba(255,91,31,0.22)");gr.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=gr;g.beginPath();g.arc(X,Y,rr,0,6.2832);g.fill();
  var ph=(((t-T0)/1000)%6.5)/6.5;
  if(ph < 0.62){
    var q=ph/0.62,R=q*M*0.85;
    g.strokeStyle="rgba(255,160,100,"+(0.38*(1-q)).toFixed(3)+")";
    g.lineWidth=1.5+7*(1-q);
    g.beginPath();g.ellipse(X,Y,R,R*tilt*1.35,0,0,6.2832);g.stroke();
  }
  g.globalCompositeOperation="source-over";
}
fit();requestAnimationFrame(loop);
