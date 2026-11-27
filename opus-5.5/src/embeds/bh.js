// Act III: black hole with accretion disk, lensed back half, photon ring
var T0=-1,last=0,P=[],S=[],N=1700,BK=10,cols=[];
for(var b=0;b < BK;b++){var u=b/(BK-1);cols.push(255+","+Math.round(80+160*u)+","+Math.round(28+190*u));}
function mk(p){p.k=Math.pow(Math.random(),1.7);p.a=Math.random()*6.2832;p.s=rnd(0.85,1.15);}
window.onfit=function(){
  P=[];for(var i=0;i < N;i++){var p={};mk(p);P.push(p);}
  S=[];for(i=0;i < 320;i++)S.push([Math.random()*W,Math.random()*H,Math.random()*1.4+0.3,Math.random()*6.28]);
};
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0){T0=t;last=t;}
  var dt=Math.min(0.05,(t-last)/1000);last=t;
  var X=W*0.68,Y=H*0.5,R=Math.min(W,H)*0.135,tilt=0.13,i,b;
  g.globalCompositeOperation="source-over";
  g.fillStyle="rgba(7,7,13,0.32)";g.fillRect(0,0,W,H);
  for(i=0;i < S.length;i++){var s=S[i];g.fillStyle="rgba(243,239,231,"+(0.22+0.16*Math.sin(t/1700+s[3])).toFixed(3)+")";g.fillRect(s[0],s[1],s[2],s[2]);}
  var back=[],front=[],lens=[];
  for(b=0;b < BK;b++){back.push(new Path2D());front.push(new Path2D());lens.push(new Path2D());}
  for(i=0;i < N;i++){
    var p=P[i],r=R*(1.55+2.75*p.k);
    var w=1.2*Math.pow(R*1.55/r,1.5)*p.s;
    var a0=p.a;p.a+=w*dt;
    var c0=Math.cos(a0),s0=Math.sin(a0),c1=Math.cos(p.a),s1=Math.sin(p.a);
    var hot=1-p.k,dop=0.5-0.5*c1;
    var bi=Math.max(0,Math.min(BK-1,Math.round((hot*0.62+dop*0.38)*(BK-1))));
    if(s1 < 0){
      back[bi].moveTo(X+c0*r,Y+s0*r*tilt);back[bi].lineTo(X+c1*r,Y+s1*r*tilt);
      var rho=R*1.07+(r-R*1.55)*0.3;
      lens[bi].moveTo(X+c0*rho,Y-Math.abs(s0)*rho);lens[bi].lineTo(X+c1*rho,Y-Math.abs(s1)*rho);
    }else{
      front[bi].moveTo(X+c0*r,Y+s0*r*tilt);front[bi].lineTo(X+c1*r,Y+s1*r*tilt);
    }
  }
  g.globalCompositeOperation="lighter";
  var halo=g.createRadialGradient(X,Y,R*0.9,X,Y,R*4.2);
  halo.addColorStop(0,"rgba(255,120,60,0.07)");halo.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=halo;g.beginPath();g.arc(X,Y,R*4.2,0,6.2832);g.fill();
  for(b=0;b < BK;b++){g.strokeStyle="rgba("+cols[b]+","+(0.3+0.6*b/(BK-1)).toFixed(3)+")";g.lineWidth=1.1+0.6*b/(BK-1);g.stroke(back[b]);}
  for(b=0;b < BK;b++){g.strokeStyle="rgba("+cols[b]+","+(0.2+0.5*b/(BK-1)).toFixed(3)+")";g.lineWidth=1;g.stroke(lens[b]);}
  g.globalCompositeOperation="source-over";
  g.fillStyle="#000";g.beginPath();g.arc(X,Y,R,0,6.2832);g.fill();
  g.globalCompositeOperation="lighter";
  g.save();g.shadowColor="rgba(255,190,140,0.95)";g.shadowBlur=26;g.strokeStyle="rgba(255,218,186,0.9)";g.lineWidth=2.4;
  g.beginPath();g.arc(X,Y,R*1.025,0,6.2832);g.stroke();g.restore();
  for(b=0;b < BK;b++){g.strokeStyle="rgba("+cols[b]+","+(0.34+0.62*b/(BK-1)).toFixed(3)+")";g.lineWidth=1.2+0.8*b/(BK-1);g.stroke(front[b]);}
  g.globalCompositeOperation="source-over";
}
fit();requestAnimationFrame(loop);
