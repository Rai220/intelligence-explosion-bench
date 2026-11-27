// Linear vs exponential vs hyperbolic growth: the hyperbola hits infinity at finite t*
var T0=-1,tb=-1,lastC=-1;
var F=[
  {f:function(x){return 1+4*x;},c:"140,135,156",name:"линейный рост",w:3},
  {f:function(x){return Math.exp(2*x);},c:"76,195,255",name:"экспонента",w:3.5},
  {f:function(x){return 1/(1-x/0.8);},c:"255,91,31",name:"гипербола",w:5}
];
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0)T0=t;
  var el=(t-T0)/1000,CY=10.5,ph=el%CY,cyc=Math.floor(el/CY);
  if(cyc!==lastC){lastC=cyc;tb=-1;}
  var tau=Math.min(1,ph/6.2);
  var fade=ph > 9.3?Math.max(0,1-(ph-9.3)/1.0):Math.min(1,ph/0.4);
  g.clearRect(0,0,W,H);g.globalAlpha=fade;
  var L=64,R=W-215,T=56,B=H-78,i;
  function px(x){return L+(R-L)*x;}
  function py(v){return B-(B-T)*(v-1)/11;}
  g.strokeStyle="rgba(243,239,231,0.08)";g.lineWidth=1;g.beginPath();
  for(i=1;i <= 5;i++){var yy=B-(B-T)*i/5;g.moveTo(L,yy);g.lineTo(R,yy);}
  for(i=1;i <= 5;i++){var xx=L+(R-L)*i/5;g.moveTo(xx,T);g.lineTo(xx,B);}
  g.stroke();
  g.strokeStyle="rgba(243,239,231,0.38)";g.lineWidth=2;g.beginPath();g.moveTo(L,T-16);g.lineTo(L,B);g.lineTo(R,B);g.stroke();
  g.fillStyle="rgba(189,184,204,0.95)";g.font="500 24px "+FONT;g.textAlign="right";
  g.fillText("время →",W-20,B+46);
  g.save();g.translate(L-22,T-10);g.rotate(-Math.PI/2);g.fillText("способности →",0,0);g.restore();
  var hitT=0.8*(11/12);
  if(tau >= hitT){
    if(tb < 0)tb=el;
    var ax=px(0.8);
    g.save();g.setLineDash([10,10]);g.strokeStyle="rgba(255,138,85,0.8)";g.lineWidth=2;g.beginPath();g.moveTo(ax,T-30);g.lineTo(ax,B);g.stroke();g.restore();
    g.fillStyle="#FF8A55";g.font="700 28px "+FONT;g.textAlign="center";g.fillText("t*",ax,B+46);
    var age=el-tb,bl=Math.exp(-age*1.4);
    var gr=g.createRadialGradient(px(hitT),T,0,px(hitT),T,300);
    gr.addColorStop(0,"rgba(255,200,160,"+(0.7*bl).toFixed(3)+")");gr.addColorStop(1,"rgba(255,91,31,0)");
    g.globalCompositeOperation="lighter";g.fillStyle=gr;g.fillRect(0,0,W,H);g.globalCompositeOperation="source-over";
  }
  g.save();g.beginPath();g.rect(L,T-40,R-L+10,B-T+40);g.clip();
  for(var k=0;k < 3;k++){
    var c=F[k],path=new Path2D(),n=220,end=tau,hx=0,hy=0;
    for(i=0;i <= n;i++){
      var x=end*i/n,v=c.f(x);
      if(k===2){if(x >= 0.799)v=60;}
      var yy2=py(Math.min(v,14));
      if(i===0)path.moveTo(px(x),yy2);else path.lineTo(px(x),yy2);
      hx=px(x);hy=yy2;
    }
    g.save();g.shadowColor="rgba("+c.c+",0.9)";g.shadowBlur=k===2?26:12;g.strokeStyle="rgb("+c.c+")";g.lineWidth=c.w;g.stroke(path);g.restore();
    if(hy > T-20){g.fillStyle="rgb("+c.c+")";g.beginPath();g.arc(hx,hy,7,0,6.2832);g.fill();}
  }
  g.restore();
  g.font="600 26px "+FONT;
  var a1=Math.min(1,Math.max(0,(tau-0.55)/0.2));
  if(a1 > 0){
    g.globalAlpha=fade*a1;
    g.textAlign="left";
    g.fillStyle="rgb(189,184,204)";g.fillText(F[0].name,px(tau)+16,py(F[0].f(tau))+9);
    g.fillStyle="rgb(76,195,255)";g.fillText(F[1].name,px(tau)+16,py(F[1].f(tau))+9);
    g.globalAlpha=fade;
  }
  if(tau >= hitT){
    g.textAlign="left";g.fillStyle="rgb(255,138,85)";
    g.fillText(F[2].name+" → ∞",px(0.8)+16,T+18);
  }
  g.globalAlpha=1;
}
fit();requestAnimationFrame(loop);
