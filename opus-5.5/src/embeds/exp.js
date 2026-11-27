// Act I: an exponential draws itself, doubling markers, sparks at the head
var T0=-1,last=0,sp=[];
function loop(t){
  requestAnimationFrame(loop);
  if(W < 2)return;
  if(T0 < 0){T0=t;last=t;}
  var dt=Math.min(0.05,(t-last)/1000);last=t;
  var el=(t-T0)/1000,CY=10,ph=el%CY;
  var p=Math.min(1,ph/5.6);
  var fade=ph > 8.6?Math.max(0,1-(ph-8.6)/1.2):Math.min(1,ph/0.35);
  g.clearRect(0,0,W,H);
  var x0=W*0.47,x1=W*0.92,y0=H*0.84,y1=H*0.1,i,u;
  function Y(v){return y0-(y0-y1)*(Math.pow(2,10*v)-1)/1023;}
  function X(v){return x0+(x1-x0)*v;}
  g.globalAlpha=fade;
  g.strokeStyle="rgba(243,239,231,0.07)";g.lineWidth=1;g.beginPath();
  for(i=0;i <= 10;i++){var gx=X(i/10);g.moveTo(gx,y1-30);g.lineTo(gx,y0);}
  for(i=0;i <= 6;i++){var gy=y0-(y0-y1)*i/6;g.moveTo(x0,gy);g.lineTo(x1+30,gy);}
  g.stroke();
  g.strokeStyle="rgba(243,239,231,0.28)";g.lineWidth=1.5;g.beginPath();g.moveTo(x0,y1-30);g.lineTo(x0,y0);g.lineTo(x1+30,y0);g.stroke();
  var n=Math.max(2,Math.round(p*260));
  var grd=g.createLinearGradient(0,y1,0,y0);grd.addColorStop(0,"rgba(255,91,31,0.34)");grd.addColorStop(1,"rgba(255,91,31,0)");
  g.beginPath();g.moveTo(X(0),y0);
  for(i=0;i <= n;i++){u=p*i/n;g.lineTo(X(u),Y(u));}
  g.lineTo(X(p),y0);g.closePath();g.fillStyle=grd;g.fill();
  var path=new Path2D();
  for(i=0;i <= n;i++){u=p*i/n;if(i===0)path.moveTo(X(u),Y(u));else path.lineTo(X(u),Y(u));}
  g.save();g.shadowColor="rgba(255,91,31,0.95)";g.shadowBlur=28;g.strokeStyle="#FF5B1F";g.lineWidth=5;g.stroke(path);g.restore();
  g.strokeStyle="rgba(255,238,226,0.92)";g.lineWidth=1.6;g.stroke(path);
  g.font="600 24px "+FONT;g.textAlign="right";
  for(var m=1;m <= 10;m++){
    var um=m/10;if(um > p+0.0001)break;
    var mx=X(um),my=Y(um);
    g.fillStyle="#FFB08A";g.beginPath();g.arc(mx,my,5,0,6.2832);g.fill();
    g.fillStyle="rgba(243,239,231,0.88)";g.fillText("×"+Math.pow(2,m),mx-12,my-14);
  }
  var hx=X(p),hy=Y(p);
  if(p < 1){for(var q=0;q < 3;q++)sp.push({x:hx,y:hy,vx:rnd(-170,70),vy:rnd(-130,170),l:1});}
  g.globalCompositeOperation="lighter";
  for(i=sp.length-1;i >= 0;i--){
    var s=sp[i];s.l-=dt*1.3;
    if(s.l <= 0){sp.splice(i,1);continue;}
    s.x+=s.vx*dt;s.y+=s.vy*dt;s.vy+=70*dt;
    g.fillStyle="rgba(255,150,90,"+(s.l*0.85).toFixed(3)+")";g.fillRect(s.x,s.y,2.2,2.2);
  }
  var hg=g.createRadialGradient(hx,hy,0,hx,hy,70);
  hg.addColorStop(0,"rgba(255,246,236,1)");hg.addColorStop(0.18,"rgba(255,140,80,0.65)");hg.addColorStop(1,"rgba(255,91,31,0)");
  g.fillStyle=hg;g.beginPath();g.arc(hx,hy,70,0,6.2832);g.fill();
  g.globalCompositeOperation="source-over";g.globalAlpha=1;
}
fit();requestAnimationFrame(loop);
