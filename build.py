import os

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Shark Man of the Abyss</title>
<style>
* { margin:0; padding:0; box-sizing:border-box; }
body { background:#000; display:flex; align-items:center; justify-content:center; height:100vh; overflow:hidden; font-family:Georgia,serif; }
#c { display:block; }
</style>
</head>
<body>
<canvas id="c" width="960" height="540"></canvas>
<script>
// === CONSTANTS ===
const CW=960,CH=540,LW=5760;
const GRAV=1200,MAXFALL=600;
const PSPD=220,JFORCE=-780,JHOLD=200;
const COYOTE=80,JBUF=100;
const BSPD=480,BW=140,BH=52,BLIFE=900;
const SWIM_SPD=260;
const BOSS_SPD=70,BOSS_ATK_CD=1000,BOSS_BLINK=300,FIRE_SPD=180,FIRE_LIFE=4000;
const ATK_CD=500,IFRAMES=2000;
const AF_DETECT=320,AF_SPD=80,AF_AGGRO=150;
const AF_ATKRENG=60,AF_ATKCD=1200;
const DOL_DETECT=350,DOL_SPD=55,DOL_SHOOT_CD=2200,DOL_PROJ_SPD=160;
const WEED_W=22,WEED_H=32,WEED_LIFE=3800;

// === STATE ===
let gs='title',score=0,lastT=0;
let heals=0,kills=0;
let scene='overworld',portal=null;
let boss=null,fires=[];

// === INPUT ===
const K={},JP={};
document.addEventListener('keydown',e=>{if(!K[e.code])JP[e.code]=true;K[e.code]=true;if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault();});
document.addEventListener('keyup',e=>{K[e.code]=false;});
function clearJP(){for(let k in JP)delete JP[k];}

// === LEVEL ===
const BOSS_PLATS=[
  {x:0,y:0,w:20,h:CH},
  {x:CW-20,y:0,w:20,h:CH},
  {x:0,y:CH-20,w:CW,h:20},
  {x:0,y:0,w:CW,h:20}
];
function getPlats(){return scene==='boss'?BOSS_PLATS:PLATS;}
const PLATS=[
  {x:0,y:500,w:LW,h:40},
  {x:200,y:380,w:200,h:24},{x:500,y:320,w:180,h:24},{x:750,y:400,w:160,h:24},
  {x:980,y:300,w:200,h:24},{x:1250,y:380,w:140,h:24},{x:1480,y:260,w:220,h:24},
  {x:1760,y:360,w:160,h:24},{x:2000,y:280,w:180,h:24},{x:2280,y:400,w:200,h:24},
  {x:2550,y:320,w:160,h:24},{x:2800,y:240,w:200,h:24},{x:3100,y:380,w:180,h:24},
  {x:3380,y:300,w:160,h:24},{x:3620,y:420,w:200,h:24},{x:3900,y:260,w:180,h:24},
  {x:4200,y:360,w:200,h:24},{x:4500,y:300,w:160,h:24},{x:4750,y:420,w:180,h:24},
  {x:5000,y:280,w:200,h:24},{x:5280,y:380,w:220,h:24},{x:5540,y:460,w:180,h:24},
];

// === PLAYER ===
let P;
function initPlayer(){
  P={x:100,y:400,vx:0,vy:0,w:90,h:110,
     onGround:false,facingRight:true,
     hp:5,maxHp:5,invincible:0,invFlash:0,
     coyote:0,jBuf:0,jHeld:0,isJumping:false,
     attacking:false,atkTimer:0,atkCd:0,
     deadTimer:0,bob:0,runF:0,runT:0};
}

// === ENEMIES ===
let enemies=[];
function makeAF(x,y){
  return{type:'anglerfish',x,y,w:70,h:55,hp:2,maxHp:2,
    vx:AF_SPD,vy:0,facingRight:true,
    state:'patrol',bob:Math.random()*Math.PI*2,
    lure:Math.random()*Math.PI*2,atkCd:0,
    hurtFlash:0,aggroFlash:0,dead:false,
    patrolDir:1,lastBob:0,mouthOpen:0};
}
function makeDolphin(x,y){
  return{type:'dolphin',x,y,w:80,h:50,hp:1,maxHp:1,
    facingRight:true,bob:Math.random()*Math.PI*2,
    shootCd:Math.random()*DOL_SHOOT_CD,
    hurtFlash:0,dead:false,
    patrolDir:1,lastBob:0};
}
function initEnemies(){
  enemies=[
    makeAF(420,476),makeAF(700,356),makeAF(1100,276),makeAF(1400,476),
    makeAF(1700,336),makeAF(2100,256),makeAF(2450,476),makeAF(2700,296),
    makeAF(3050,476),makeAF(3300,236),makeAF(3700,476),makeAF(4050,476),
    makeAF(4300,336),makeAF(4600,476),makeAF(4900,256),makeAF(5200,476),makeAF(5500,436),
    makeDolphin(900,274),makeDolphin(1600,354),makeDolphin(2300,474),
    makeDolphin(3200,298),makeDolphin(4000,238),makeDolphin(4800,354),makeDolphin(5400,458),
  ];
}

// === PROJECTILES ===
let blasts=[];
let weeds=[];

// === PARTICLES ===
let parts=[];
let bubbles=[];
function initBubbles(){
  bubbles=[];
  for(let i=0;i<40;i++) bubbles.push({
    x:Math.random()*CW,y:Math.random()*CH,
    r:1+Math.random()*2,
    vx:(Math.random()-0.5)*12,vy:-(15+Math.random()*15),
    a:0.3+Math.random()*0.3
  });
}
function spawnSplash(x,y){
  for(let i=0;i<10;i++){
    const ang=Math.PI*2*i/10+(Math.random()-0.5)*0.5;
    const spd=60+Math.random()*100;
    parts.push({x,y,vx:Math.cos(ang)*spd,vy:Math.sin(ang)*spd,
      life:400,max:400,r:2+Math.random()*3,col:'#00bcd4',t:'drop'});
  }
}
function spawnDeath(x,y){
  for(let i=0;i<9;i++){
    const ang=Math.PI*2*i/9;
    const spd=50+Math.random()*80;
    parts.push({x,y,vx:Math.cos(ang)*spd,vy:Math.sin(ang)*spd-50,
      life:600,max:600,r:3+Math.random()*4,col:i===0?'#39ff14':'#1a1a2e',t:'frag'});
  }
}

// === CAMERA ===
let cam={x:0,shakeX:0,shakeY:0,shakeT:0};
function updateCam(dt){
  if(scene==='boss'){cam.x=0;if(cam.shakeT>0){cam.shakeT-=dt*1000;const m=4*(cam.shakeT/300);cam.shakeX=(Math.random()-0.5)*m*2;cam.shakeY=(Math.random()-0.5)*m*2;}else{cam.shakeX=0;cam.shakeY=0;}return;}
  const tx=P.x-CW/2;
  cam.x+=(tx-cam.x)*(1-Math.pow(0.1,dt*10));
  cam.x=Math.max(0,Math.min(LW-CW,cam.x));
  if(cam.shakeT>0){
    cam.shakeT-=dt*1000;
    const m=4*(cam.shakeT/300);
    cam.shakeX=(Math.random()-0.5)*m*2;
    cam.shakeY=(Math.random()-0.5)*m*2;
  }else{cam.shakeX=0;cam.shakeY=0;}
}
function shake(){cam.shakeT=300;}

// === PHYSICS ===
function resolveAABB(obj){
  for(const p of getPlats()){
    if(obj.x+obj.w>p.x&&obj.x<p.x+p.w&&obj.y+obj.h>p.y&&obj.y<p.y+p.h){
      const oL=(obj.x+obj.w)-p.x,oR=(p.x+p.w)-obj.x;
      const oT=(obj.y+obj.h)-p.y,oB=(p.y+p.h)-obj.y;
      if(Math.min(oT,oB)<Math.min(oL,oR)){
        if(oT<oB){obj.y=p.y-obj.h;if(obj.vy>0){obj.vy=0;obj.onGround=true;}}
        else{obj.y=p.y+p.h;if(obj.vy<0)obj.vy=0;}
      }else{
        if(oL<oR){obj.x=p.x-obj.w;obj.vx=0;}
        else{obj.x=p.x+p.w;obj.vx=0;}
      }
    }
  }
}

// === UPDATE PLAYER ===
function updatePlayer(dt){
  if(scene==='boss'){updatePlayerSwim(dt);return;}
  const ms=dt*1000;
  P.bob+=dt*Math.PI*2;
  P.runT+=ms;if(P.runT>120){P.runT=0;P.runF=(P.runF+1)%4;}
  if(P.invincible>0){P.invincible-=ms;P.invFlash=(P.invFlash+ms)%200;}
  if(P.atkCd>0)P.atkCd-=ms;
  if(P.atkTimer>0){P.atkTimer-=ms;if(P.atkTimer<=0)P.attacking=false;}
  if(P.coyote>0)P.coyote-=ms;
  if(P.jBuf>0)P.jBuf-=ms;

  // move
  if(K['ArrowLeft']||K['KeyA']){P.vx=-PSPD;P.facingRight=false;}
  else if(K['ArrowRight']||K['KeyD']){P.vx=PSPD;P.facingRight=true;}
  else P.vx=0;

  // jump — W / ArrowUp only (Space is shoot)
  if(JP['ArrowUp']||JP['KeyW'])P.jBuf=JBUF;
  if(P.jBuf>0&&(P.onGround||P.coyote>0)){
    P.vy=JFORCE;P.isJumping=true;P.jHeld=0;
    P.jBuf=0;P.coyote=0;P.onGround=false;
  }
  if(P.isJumping&&(K['ArrowUp']||K['KeyW'])){
    P.jHeld+=ms;if(P.jHeld>JHOLD)P.isJumping=false;
  }else P.isJumping=false;
  if(JP['KeyH']&&heals>0&&P.hp<P.maxHp){heals--;P.hp=Math.min(P.maxHp,P.hp+2);}

  // shoot — Space bar; fires 3 forward bolts + 1 downward bolt
  if(JP['Space']&&P.atkCd<=0){
    P.attacking=true;P.atkTimer=160;P.atkCd=ATK_CD;
    const dir=P.facingRight?1:-1;
    const originX=P.facingRight?P.x+P.w+10:P.x-BW-10;
    const originY=P.y+P.h/2-BH/2;
    // forward spread
    for(const ang of [0,0.38,-0.38]){
      blasts.push({
        x:originX,y:originY,
        vx:dir*BSPD*Math.cos(ang),
        vy:BSPD*Math.sin(ang),
        angle:dir>0?ang:-ang,
        life:BLIFE,hit:false
      });
    }
    // downward blast from feet
    blasts.push({
      x:P.x+P.w/2-BH/2,
      y:P.y+P.h+4,
      vx:0,vy:BSPD,
      angle:Math.PI/2,
      life:BLIFE,hit:false
    });
  }

  // gravity
  P.vy+=GRAV*dt;if(P.vy>MAXFALL)P.vy=MAXFALL;
  const wasGround=P.onGround;
  P.onGround=false;
  P.x+=P.vx*dt;P.y+=P.vy*dt;
  P.x=Math.max(0,Math.min((scene==='boss'?CW:LW)-P.w,P.x));
  resolveAABB(P);
  if(P.vy>0){for(const e of enemies){if(e.dead)continue;if(P.x+P.w>e.x&&P.x<e.x+e.w&&P.y+P.h>=e.y&&P.y+P.h<=e.y+e.h*0.6){e.hp-=2;e.hurtFlash=200;spawnSplash(e.x+e.w/2,e.y);if(e.hp<=0){e.dead=true;score+=100;spawnDeath(e.x+e.w/2,e.y+e.h/2);onKill();}P.vy=JFORCE*0.6;P.isJumping=true;P.jHeld=0;break;}}}
  if(wasGround&&!P.onGround)P.coyote=COYOTE;
  if(P.y>CH+100)P.hp=0;
}

function updatePlayerSwim(dt){
  const ms=dt*1000;
  P.bob+=dt*Math.PI*2;
  P.runT+=ms;if(P.runT>120){P.runT=0;P.runF=(P.runF+1)%4;}
  if(P.invincible>0){P.invincible-=ms;P.invFlash=(P.invFlash+ms)%200;}
  if(P.atkCd>0)P.atkCd-=ms;
  if(P.atkTimer>0){P.atkTimer-=ms;if(P.atkTimer<=0)P.attacking=false;}

  // 8-direction swim with exponential decay
  if(K['ArrowLeft']||K['KeyA']){P.vx=-SWIM_SPD;P.facingRight=false;}
  else if(K['ArrowRight']||K['KeyD']){P.vx=SWIM_SPD;P.facingRight=true;}
  else P.vx*=Math.pow(0.001,dt);
  if(K['ArrowUp']||K['KeyW'])P.vy=-SWIM_SPD;
  else if(K['ArrowDown']||K['KeyS'])P.vy=SWIM_SPD;
  else P.vy*=Math.pow(0.001,dt);

  // shoot — forward 3-bolt spread only
  if(JP['Space']&&P.atkCd<=0){
    P.attacking=true;P.atkTimer=160;P.atkCd=ATK_CD;
    const dir=P.facingRight?1:-1;
    const originX=P.facingRight?P.x+P.w+10:P.x-BW-10;
    const originY=P.y+P.h/2-BH/2;
    for(const ang of [0,0.38,-0.38]){
      blasts.push({
        x:originX,y:originY,
        vx:dir*BSPD*Math.cos(ang),
        vy:BSPD*Math.sin(ang),
        angle:dir>0?ang:-ang,
        life:BLIFE,hit:false
      });
    }
  }

  if(JP['KeyH']&&heals>0&&P.hp<P.maxHp){heals--;P.hp=Math.min(P.maxHp,P.hp+2);}

  P.x+=P.vx*dt;P.y+=P.vy*dt;
  resolveAABB(P);
}

// === UPDATE ENEMIES ===
function updateAFE(e,dt){
  const ms=dt*1000;
  e.lure+=dt*Math.PI*2/1.5;
  e.bob+=dt*Math.PI*2*0.6;
  if(e.hurtFlash>0)e.hurtFlash-=ms;
  if(e.aggroFlash>0)e.aggroFlash-=ms;
  if(e.atkCd>0)e.atkCd-=ms;

  const px=P.x+P.w/2,py=P.y+P.h/2;
  const ex=e.x+e.w/2,ey=e.y+e.h/2;
  const dx=px-ex,dist=Math.abs(dx);

  if(e.state==='patrol'){
    e.x+=AF_SPD*dt*e.patrolDir;
    const bob=Math.sin(e.bob)*6;
    e.y+=(bob-e.lastBob);e.lastBob=bob;
    let edge=false;
    for(const p of getPlats()){
      if(e.x+e.w>p.x&&e.x<p.x+p.w&&Math.abs((e.y+e.h)-p.y)<20){
        if((e.patrolDir>0&&e.x+e.w>p.x+p.w-10)||(e.patrolDir<0&&e.x<p.x+10))edge=true;
      }
    }
    if(edge||e.x<=0||e.x+e.w>=LW)e.patrolDir*=-1;
    e.facingRight=e.patrolDir>0;
    if(dist<AF_DETECT){e.state='aggro';e.aggroFlash=200;}
  } else if(e.state==='aggro'){
    const dir=dx>0?1:-1;
    e.x+=dir*AF_AGGRO*dt;e.facingRight=dir>0;
    const touching=e.x+e.w>P.x&&e.x<P.x+P.w&&e.y+e.h>P.y&&e.y<P.y+P.h;
    if(touching){e.state='attack';e.mouthOpen=1;}
    if(dist>AF_DETECT*1.5)e.state='patrol';
  } else if(e.state==='attack'){
    const touching=e.x+e.w>P.x&&e.x<P.x+P.w&&e.y+e.h>P.y&&e.y<P.y+P.h;
    if(e.atkCd<=0&&touching){
      if(P.invincible<=0){
        P.hp-=1;P.invincible=IFRAMES;P.invFlash=0;shake();
        if(P.hp<=0){gs='dead';P.deadTimer=3000;}
      }
      e.atkCd=AF_ATKCD;
    }
    if(!touching){e.state='aggro';e.mouthOpen=0;}
  }
  e.x=Math.max(0,Math.min(LW-e.w,e.x));
}

function updateDolphinE(e,dt){
  const ms=dt*1000;
  e.bob+=dt*Math.PI*2*0.45;
  if(e.hurtFlash>0)e.hurtFlash-=ms;
  if(e.shootCd>0)e.shootCd-=ms;

  // patrol
  e.x+=DOL_SPD*dt*e.patrolDir;
  const bob=Math.sin(e.bob)*9;
  e.y+=(bob-e.lastBob);e.lastBob=bob;
  let edge=false;
  for(const p of getPlats()){
    if(e.x+e.w>p.x&&e.x<p.x+p.w&&Math.abs((e.y+e.h)-p.y)<20){
      if((e.patrolDir>0&&e.x+e.w>p.x+p.w-10)||(e.patrolDir<0&&e.x<p.x+10))edge=true;
    }
  }
  if(edge||e.x<=0||e.x+e.w>=LW)e.patrolDir*=-1;

  // detect and shoot
  const px=P.x+P.w/2,py=P.y+P.h/2;
  const ex=e.x+e.w/2,ey=e.y+e.h/2;
  const dx=px-ex,dy=py-ey;
  const dist=Math.sqrt(dx*dx+dy*dy);
  if(dist<DOL_DETECT){
    e.facingRight=dx>0;
    if(e.shootCd<=0){
      const ang=Math.atan2(dy,dx);
      weeds.push({
        x:ex+Math.cos(ang)*(e.w/2+4)-WEED_W/2,
        y:ey+Math.sin(ang)*(e.h/2+4)-WEED_H/2,
        vx:Math.cos(ang)*DOL_PROJ_SPD,
        vy:Math.sin(ang)*DOL_PROJ_SPD,
        life:WEED_LIFE,t:0
      });
      e.shootCd=DOL_SHOOT_CD;
    }
  } else {
    e.facingRight=e.patrolDir>0;
  }
  e.x=Math.max(0,Math.min(LW-e.w,e.x));
}

function updateEnemies(dt){
  for(const e of enemies){
    if(e.dead)continue;
    if(e.type==='dolphin')updateDolphinE(e,dt);
    else updateAFE(e,dt);
  }
}

function onKill(){kills++;if(kills%3===0&&heals<5)heals++;if(kills===24&&scene==='overworld'&&!portal)portal={x:P.x+P.w/2-30,y:P.y+P.h-80,w:60,h:80,t:0};}
function updatePortal(dt){
  if(scene!=='overworld'||!portal)return;
  portal.t+=dt*1000;
  if(P.x+P.w>portal.x&&P.x<portal.x+portal.w&&P.y+P.h>portal.y&&P.y<portal.y+portal.h)enterBoss();
}
function enterBoss(){
  scene='boss';
  P.x=CW/2-P.w/2;P.y=CH/2-P.h/2;P.vx=0;P.vy=0;
  enemies.length=0;blasts.length=0;weeds.length=0;parts.length=0;
  portal=null;
  fires.length=0;
  spawnBoss();
}
function spawnBoss(){
  boss={x:CW/2-80,y:120,w:160,h:140,hp:100,maxHp:100,
    vx:0,vy:0,tx:0,ty:0,retargetT:0,
    atkT:0,blinkT:0,blinking:false,hurtFlash:0,dead:false,bob:0};
  pickBossTarget();
}
function pickBossTarget(){
  boss.tx=100+Math.random()*(CW-200-boss.w);
  boss.ty=60+Math.random()*(CH-120-boss.h);
  boss.retargetT=1500+Math.random()*1500;
}
function updateBoss(dt){
  if(!boss||boss.dead)return;
  const ms=dt*1000;
  boss.bob+=dt*Math.PI*2*0.4;
  if(boss.hurtFlash>0)boss.hurtFlash-=ms;
  boss.retargetT-=ms;
  if(boss.retargetT<=0)pickBossTarget();

  const cx=boss.x+boss.w/2,cy=boss.y+boss.h/2;
  const tcx=boss.tx+boss.w/2,tcy=boss.ty+boss.h/2;
  const dx=tcx-cx,dy=tcy-cy;
  const d=Math.sqrt(dx*dx+dy*dy)||1;
  boss.vx=(dx/d)*BOSS_SPD;boss.vy=(dy/d)*BOSS_SPD;
  boss.x+=boss.vx*dt;boss.y+=boss.vy*dt;
  boss.x=Math.max(20,Math.min(CW-20-boss.w,boss.x));
  boss.y=Math.max(20,Math.min(CH-20-boss.h,boss.y));

  boss.atkT+=ms;
  if(!boss.blinking&&boss.atkT>=BOSS_ATK_CD-BOSS_BLINK){
    boss.blinking=true;boss.blinkT=BOSS_BLINK;
  }
  if(boss.blinking){
    boss.blinkT-=ms;
    if(boss.blinkT<=0){
      const a0=Math.random()*Math.PI*2;
      const bcx=boss.x+boss.w/2,bcy=boss.y+boss.h/2;
      for(let i=0;i<8;i++){
        const a=a0+i*Math.PI/4;
        fires.push({x:bcx,y:bcy,vx:Math.cos(a)*FIRE_SPD,vy:Math.sin(a)*FIRE_SPD,life:FIRE_LIFE,t:0});
      }
      boss.blinking=false;boss.atkT=0;
    }
  }

  if(P.invincible<=0&&P.x+P.w>boss.x&&P.x<boss.x+boss.w&&P.y+P.h>boss.y&&P.y<boss.y+boss.h){
    P.hp-=1;P.invincible=IFRAMES;P.invFlash=0;shake();
    if(P.hp<=0){gs='dead';P.deadTimer=3000;}
  }
}
function updateFires(dt){
  const ms=dt*1000;
  for(let i=fires.length-1;i>=0;i--){
    const f=fires[i];
    f.life-=ms;f.t+=ms;
    f.x+=f.vx*dt;f.y+=f.vy*dt;
    if(f.life<=0){fires.splice(i,1);continue;}
    let hit=false;
    for(const p of getPlats()){
      if(f.x+16>p.x&&f.x-16<p.x+p.w&&f.y+16>p.y&&f.y-16<p.y+p.h){
        fires.splice(i,1);hit=true;break;
      }
    }
    if(hit)continue;
    if(P.invincible<=0&&f.x+16>P.x&&f.x-16<P.x+P.w&&f.y+16>P.y&&f.y-16<P.y+P.h){
      P.hp-=1;P.invincible=IFRAMES;P.invFlash=0;shake();
      if(P.hp<=0){gs='dead';P.deadTimer=3000;}
      fires.splice(i,1);
    }
  }
}
function drawPortal(){
  if(!portal)return;
  const cx=portal.x+portal.w/2,cy=portal.y+portal.h/2;
  const pulse=0.5+0.5*Math.sin(portal.t*0.005);
  ctx.save();
  ctx.globalAlpha=0.6+0.4*pulse;
  const g=ctx.createRadialGradient(cx,cy,0,cx,cy,40);
  g.addColorStop(0,'#00e5ff');g.addColorStop(1,'transparent');
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(cx,cy,40,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#00e5ff';ctx.lineWidth=2;ctx.globalAlpha=0.8;
  for(let i=0;i<4;i++){
    const a=portal.t*0.003+i*Math.PI/2;
    ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(cx+Math.cos(a)*30,cy+Math.sin(a)*30);ctx.stroke();
  }
  ctx.fillStyle='#fff';ctx.globalAlpha=1;
  ctx.beginPath();ctx.arc(cx,cy,4,0,Math.PI*2);ctx.fill();
  ctx.restore();
}

// === UPDATE BLASTS ===
function updateBlasts(dt){
  const ms=dt*1000;
  for(let i=blasts.length-1;i>=0;i--){
    const b=blasts[i];
    b.life-=ms;b.x+=b.vx*dt;b.y+=b.vy*dt;
    if(b.life<=0||b.hit){blasts.splice(i,1);continue;}
    if(b.x<0||b.x+BW>LW){spawnSplash(b.x+BW/2,b.y+BH/2);blasts.splice(i,1);continue;}
    let hitW=false;
    for(const p of getPlats()){
      if(b.x+BW>p.x&&b.x<p.x+p.w&&b.y+BH>p.y&&b.y<p.y+p.h){
        spawnSplash(b.x+BW/2,b.y+BH/2);blasts.splice(i,1);hitW=true;break;
      }
    }
    if(hitW)continue;
    if(scene==='boss'&&boss&&!boss.dead){
      if(b.x+BW>boss.x&&b.x<boss.x+boss.w&&b.y+BH>boss.y&&b.y<boss.y+boss.h){
        boss.hp-=1;boss.hurtFlash=200;spawnSplash(b.x+BW/2,b.y+BH/2);
        if(boss.hp<=0){boss.dead=true;spawnDeath(boss.x+boss.w/2,boss.y+boss.h/2);gs='victory';}
        b.hit=true;continue;
      }
    }
    for(const e of enemies){
      if(e.dead)continue;
      if(b.x+BW>e.x&&b.x<e.x+e.w&&b.y+BH>e.y&&b.y<e.y+e.h){
        e.hp-=1;e.hurtFlash=200;
        if(b.vx!==0)e.x+=b.vx>0?80:-80;
        spawnSplash(b.x+BW/2,b.y+BH/2);
        if(e.hp<=0){e.dead=true;score+=100;spawnDeath(e.x+e.w/2,e.y+e.h/2);onKill();}
        b.hit=true;break;
      }
    }
  }
}

// === UPDATE WEEDS ===
function updateWeeds(dt){
  const ms=dt*1000;
  for(let i=weeds.length-1;i>=0;i--){
    const w=weeds[i];
    w.life-=ms;w.t+=ms;
    w.x+=w.vx*dt;w.y+=w.vy*dt;
    if(w.life<=0){weeds.splice(i,1);continue;}
    let hit=false;
    for(const p of getPlats()){
      if(w.x+WEED_W>p.x&&w.x<p.x+p.w&&w.y+WEED_H>p.y&&w.y<p.y+p.h){
        weeds.splice(i,1);hit=true;break;
      }
    }
    if(hit)continue;
    if(w.x+WEED_W>P.x&&w.x<P.x+P.w&&w.y+WEED_H>P.y&&w.y<P.y+P.h){
      if(P.invincible<=0){
        P.hp-=1;P.invincible=IFRAMES;P.invFlash=0;shake();
        if(P.hp<=0){gs='dead';P.deadTimer=3000;}
      }
      weeds.splice(i,1);
    }
  }
}

// === UPDATE PARTICLES ===
function updateParts(dt){
  const ms=dt*1000;
  for(let i=parts.length-1;i>=0;i--){
    const p=parts[i];p.life-=ms;
    p.x+=p.vx*dt;p.y+=p.vy*dt;
    if(p.t==='drop')p.vy+=200*dt;
    if(p.life<=0)parts.splice(i,1);
  }
  for(const b of bubbles){
    b.x+=b.vx*dt;b.y+=b.vy*dt;
    if(b.y+b.r<0){b.y=CH+b.r;b.x=Math.random()*CW;}
  }
}

// === CANVAS ===
const canvas=document.getElementById('c');
const ctx=canvas.getContext('2d');

// === DRAW ===
function drawBG(){
  const g=ctx.createLinearGradient(0,0,0,CH);
  g.addColorStop(0,'#050a14');g.addColorStop(0.6,'#060d1a');g.addColorStop(1,'#030608');
  ctx.fillStyle=g;ctx.fillRect(0,0,CW,CH);
}

function drawParallax(cx){
  ctx.save();
  ctx.globalAlpha=0.3;ctx.fillStyle='#0d1f2d';
  const fo=cx*0.2;
  for(let i=0;i<12;i++){
    const bx=((i*420-fo)%(CW+200))-100;
    ctx.fillRect(bx,CH-(80+(i*37)%120),60+(i*23)%80,80+(i*37)%120);
  }
  ctx.globalAlpha=0.4;ctx.fillStyle='#0a1628';
  const mo=cx*0.5;
  for(let i=0;i<8;i++){
    const bx=((i*650-mo)%(CW+300))-150;
    ctx.fillRect(bx,CH-(60+(i*41)%100),100+(i*31)%100,60+(i*41)%100);
  }
  ctx.globalAlpha=0.45;ctx.fillStyle='#0e1b28';
  const so=cx*0.6;
  for(let i=0;i<10;i++){
    const sx=((i*480+200-so)%(CW+300))-100;
    const sh=40+(i*53)%80;
    ctx.beginPath();ctx.moveTo(sx-12,0);ctx.lineTo(sx+12,0);ctx.lineTo(sx,sh);
    ctx.closePath();ctx.fill();
  }
  ctx.restore();
}

function drawBubbles(){
  for(const b of bubbles){
    ctx.save();ctx.globalAlpha=b.a;
    ctx.fillStyle='#c8e8ff';
    ctx.beginPath();ctx.arc(b.x,b.y,b.r,0,Math.PI*2);ctx.fill();
    ctx.restore();
  }
}

function drawPlat(p){
  ctx.fillStyle='#1a2a3a';ctx.fillRect(p.x,p.y,p.w,p.h);
  ctx.fillStyle='#243845';ctx.fillRect(p.x,p.y,p.w,8);
  ctx.fillStyle='#2a4a3a';
  for(let cx=p.x+12;cx<p.x+p.w-10;cx+=28){
    ctx.beginPath();ctx.arc(cx,p.y,4,Math.PI,0);ctx.fill();
  }
  ctx.strokeStyle='#00e5ff22';ctx.lineWidth=1;ctx.strokeRect(p.x,p.y,p.w,p.h);
}

function drawAF(e){
  ctx.save();
  if(e.hurtFlash>0)ctx.filter='brightness(8)';
  const bob=Math.sin(e.bob)*6;
  const cx=e.x+e.w/2,cy=e.y+e.h/2+bob;
  ctx.translate(cx,cy);
  if(!e.facingRight)ctx.scale(-1,1);

  ctx.beginPath();ctx.ellipse(0,0,35,27,0,0,Math.PI*2);
  ctx.fillStyle='#1a1a2e';ctx.fill();
  ctx.strokeStyle='#000';ctx.lineWidth=3;ctx.stroke();

  ctx.save();ctx.globalAlpha=0.14;ctx.fillStyle='#5533aa';
  ctx.beginPath();ctx.ellipse(-5,-5,25,18,-0.3,0,Math.PI*2);ctx.fill();ctx.restore();

  const mg=e.mouthOpen*16;
  ctx.beginPath();ctx.moveTo(-35,4);
  ctx.quadraticCurveTo(-15,4+mg,0,4+mg);
  ctx.quadraticCurveTo(15,4+mg,35,4);
  ctx.lineTo(35,26);ctx.quadraticCurveTo(0,31,-35,26);ctx.closePath();
  ctx.fillStyle='#220000';ctx.fill();ctx.strokeStyle='#000';ctx.lineWidth=2;ctx.stroke();

  ctx.fillStyle='#ddd';
  for(let ti=-3;ti<=3;ti++){
    const tx=ti*9;
    ctx.beginPath();ctx.moveTo(tx-4,4);ctx.lineTo(tx+4,4);ctx.lineTo(tx,11);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(tx-4,4+mg);ctx.lineTo(tx+4,4+mg);ctx.lineTo(tx,4+mg-7);ctx.closePath();ctx.fill();
  }

  ctx.fillStyle='#e8e000';ctx.beginPath();ctx.ellipse(12,-8,12,14,0.2,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#000';ctx.lineWidth=2;ctx.stroke();
  ctx.fillStyle='#000';ctx.beginPath();ctx.ellipse(12,-8,3,10,0.2,0,Math.PI*2);ctx.fill();

  ctx.fillStyle='#111128';
  ctx.beginPath();ctx.moveTo(-30,0);ctx.lineTo(-44,-10);ctx.lineTo(-37,8);ctx.closePath();ctx.fill();
  ctx.beginPath();ctx.moveTo(30,0);ctx.lineTo(44,-10);ctx.lineTo(37,8);ctx.closePath();ctx.fill();

  ctx.strokeStyle='#334';ctx.lineWidth=2;
  ctx.beginPath();ctx.moveTo(8,-27);ctx.bezierCurveTo(14,-50,28,-55,26,-62);ctx.stroke();

  const lp=e.aggroFlash>0?1:(0.5+0.5*Math.sin(e.lure));
  const lc=e.aggroFlash>0?'#fff':'#00ffcc';
  ctx.save();ctx.globalAlpha=lp*0.35;
  const lg=ctx.createRadialGradient(26,-62,0,26,-62,18);
  lg.addColorStop(0,lc);lg.addColorStop(1,'transparent');
  ctx.fillStyle=lg;ctx.beginPath();ctx.arc(26,-62,18,0,Math.PI*2);ctx.fill();ctx.restore();
  ctx.fillStyle=lc;ctx.globalAlpha=0.5+0.5*lp;
  ctx.beginPath();ctx.arc(26,-62,6,0,Math.PI*2);ctx.fill();
  ctx.globalAlpha=1;ctx.strokeStyle='#000';ctx.lineWidth=1.5;ctx.stroke();

  ctx.restore();
}

function drawDolphin(e){
  ctx.save();
  if(e.hurtFlash>0)ctx.filter='brightness(8)';
  const bob=Math.sin(e.bob)*9;
  const cx=e.x+e.w/2,cy=e.y+e.h/2+bob;
  ctx.translate(cx,cy);
  if(!e.facingRight)ctx.scale(-1,1);

  const DC='#6a9ab0',DB='#d8eef8',DD='#2a5a70';

  // tail fluke (drawn first, at back)
  ctx.fillStyle=DC;ctx.strokeStyle=DD;ctx.lineWidth=2;
  ctx.beginPath();
  ctx.moveTo(-34,0);
  ctx.quadraticCurveTo(-52,-18,-44,-24);
  ctx.quadraticCurveTo(-38,-8,-26,0);
  ctx.closePath();ctx.fill();ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(-34,0);
  ctx.quadraticCurveTo(-52,18,-44,24);
  ctx.quadraticCurveTo(-38,8,-26,0);
  ctx.closePath();ctx.fill();ctx.stroke();

  // main body
  ctx.fillStyle=DC;
  ctx.beginPath();ctx.ellipse(-3,0,34,20,0,0,Math.PI*2);ctx.fill();ctx.stroke();

  // belly
  ctx.fillStyle=DB;
  ctx.beginPath();ctx.ellipse(3,6,24,12,0,0,Math.PI*2);ctx.fill();

  // rostrum (beak)
  ctx.fillStyle=DC;
  ctx.beginPath();
  ctx.moveTo(22,-6);ctx.lineTo(46,-2);ctx.lineTo(46,4);ctx.lineTo(22,8);
  ctx.closePath();ctx.fill();ctx.stroke();
  // smile line
  ctx.strokeStyle=DD;ctx.lineWidth=1.5;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(26,2);ctx.quadraticCurveTo(36,6,44,3);ctx.stroke();
  ctx.lineCap='butt';

  // dorsal fin
  ctx.fillStyle='#4a7a96';ctx.strokeStyle=DD;ctx.lineWidth=2;
  ctx.beginPath();
  ctx.moveTo(-4,-20);
  ctx.quadraticCurveTo(10,-46,20,-22);
  ctx.quadraticCurveTo(8,-20,-4,-20);
  ctx.closePath();ctx.fill();ctx.stroke();

  // pectoral fin
  ctx.fillStyle='#4a7a96';
  ctx.beginPath();
  ctx.moveTo(8,6);ctx.lineTo(22,22);ctx.lineTo(0,16);
  ctx.closePath();ctx.fill();ctx.stroke();

  // eye
  ctx.fillStyle='#000';ctx.beginPath();ctx.arc(20,-5,5,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#5599cc';ctx.beginPath();ctx.arc(20,-5,3,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#000';ctx.beginPath();ctx.arc(20,-5,1.5,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(255,255,255,0.7)';ctx.beginPath();ctx.arc(21,-6,1.5,0,Math.PI*2);ctx.fill();

  ctx.restore();
}

// === SHARK MAN CHARACTER ===
// Drawn centered at (0,0), facing right. atk tilts the trident arm on attack.
function drawSharkManShape(atk){
  const SK='#6ab0c8',BL='#cce8f4',SH='#1a5fb4',DK='#1c2a38',GD='#ffd700',TH='#f0ece0';

  // LEGS
  ctx.fillStyle=DK;
  ctx.beginPath();ctx.roundRect(-21,22,15,30,3);ctx.fill();
  ctx.beginPath();ctx.roundRect(6,22,15,30,3);ctx.fill();
  // fin-feet
  ctx.fillStyle='#3a7080';ctx.strokeStyle='#1a4050';ctx.lineWidth=1.5;
  ctx.beginPath();ctx.moveTo(-21,50);ctx.lineTo(-33,62);ctx.lineTo(-6,52);ctx.closePath();ctx.fill();ctx.stroke();
  ctx.beginPath();ctx.moveTo(21,50);ctx.lineTo(33,62);ctx.lineTo(6,52);ctx.closePath();ctx.fill();ctx.stroke();

  // back arm
  ctx.fillStyle=SK;
  ctx.beginPath();ctx.roundRect(-37,-8,14,26,4);ctx.fill();
  ctx.beginPath();ctx.arc(-30,18,8,0,Math.PI*2);ctx.fill();

  // torso
  ctx.fillStyle=SH;ctx.strokeStyle='#0d3070';ctx.lineWidth=2;
  ctx.beginPath();ctx.roundRect(-24,-14,48,38,6);ctx.fill();ctx.stroke();

  // front arm + trident
  ctx.fillStyle=SK;
  ctx.save();
  if(atk)ctx.rotate(-0.28);
  ctx.beginPath();ctx.roundRect(23,-8,14,26,4);ctx.fill();
  ctx.beginPath();ctx.arc(30,18,8,0,Math.PI*2);ctx.fill();
  const ta=-1.18,tl=54;
  const ex=Math.cos(ta)*tl,ey=Math.sin(ta)*tl;
  const px=Math.cos(ta+Math.PI/2),py=Math.sin(ta+Math.PI/2);
  const fx=Math.cos(ta),fy=Math.sin(ta);
  ctx.strokeStyle=GD;ctx.lineWidth=3;ctx.shadowColor=GD;ctx.shadowBlur=8;
  ctx.beginPath();ctx.moveTo(30,14);ctx.lineTo(30+ex,14+ey);ctx.stroke();
  ctx.lineWidth=2;
  ctx.beginPath();ctx.moveTo(30+ex,14+ey);ctx.lineTo(30+ex+fx*14,14+ey+fy*14);ctx.stroke();
  for(const s of[-1,1]){
    ctx.beginPath();
    ctx.moveTo(30+ex+px*s*7,14+ey+py*s*7);
    ctx.lineTo(30+ex+px*s*7+fx*10,14+ey+py*s*7+fy*10);
    ctx.stroke();
  }
  ctx.beginPath();ctx.moveTo(30+ex-px*9,14+ey-py*9);ctx.lineTo(30+ex+px*9,14+ey+py*9);ctx.stroke();
  ctx.shadowBlur=0;
  ctx.restore();

  // skull base
  ctx.fillStyle=SK;ctx.strokeStyle='#2a5868';ctx.lineWidth=2;
  ctx.beginPath();ctx.ellipse(-4,-32,22,20,0,0,Math.PI*2);ctx.fill();ctx.stroke();

  // snout
  ctx.fillStyle=SK;
  ctx.beginPath();
  ctx.moveTo(-3,-50);ctx.quadraticCurveTo(36,-48,40,-32);ctx.quadraticCurveTo(36,-15,-3,-13);
  ctx.closePath();ctx.fill();
  ctx.strokeStyle='#2a5868';ctx.lineWidth=2;
  ctx.beginPath();
  ctx.moveTo(-3,-50);ctx.quadraticCurveTo(36,-48,40,-32);ctx.quadraticCurveTo(36,-15,-3,-13);
  ctx.stroke();

  // belly stripe
  ctx.fillStyle=BL;
  ctx.beginPath();
  ctx.moveTo(0,-44);ctx.quadraticCurveTo(30,-42,34,-32);ctx.quadraticCurveTo(30,-21,0,-19);
  ctx.closePath();ctx.fill();

  // dorsal fin
  ctx.fillStyle='#3a7080';ctx.strokeStyle='#1a4050';ctx.lineWidth=2;
  ctx.beginPath();ctx.moveTo(-14,-50);ctx.lineTo(-5,-74);ctx.lineTo(12,-50);ctx.closePath();
  ctx.fill();ctx.stroke();

  // gills
  ctx.strokeStyle='#1a4050';ctx.lineWidth=2;ctx.lineCap='round';
  for(let i=0;i<3;i++){
    ctx.beginPath();
    ctx.moveTo(-18+i*3,-47+i*4);
    ctx.quadraticCurveTo(-25+i*3,-36+i*4,-18+i*3,-25+i*4);
    ctx.stroke();
  }
  ctx.lineCap='butt';

  // mouth
  ctx.fillStyle=DK;
  ctx.beginPath();
  ctx.moveTo(6,-26);ctx.quadraticCurveTo(26,-24,38,-32);ctx.quadraticCurveTo(26,-40,6,-38);
  ctx.closePath();ctx.fill();
  ctx.fillStyle=TH;
  for(let i=0;i<4;i++){
    const ttx=10+i*6.5;
    ctx.beginPath();ctx.moveTo(ttx,-38);ctx.lineTo(ttx+4,-38);ctx.lineTo(ttx+2,-31);ctx.closePath();ctx.fill();
    ctx.beginPath();ctx.moveTo(ttx+1,-26);ctx.lineTo(ttx+5,-26);ctx.lineTo(ttx+3,-33);ctx.closePath();ctx.fill();
  }

  // eye
  ctx.fillStyle='#000';
  ctx.beginPath();ctx.ellipse(14,-36,7,8,0.2,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#d8cc00';
  ctx.beginPath();ctx.ellipse(14,-36,4.5,5.5,0.2,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#000';
  ctx.beginPath();ctx.arc(14,-36,3,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='rgba(255,255,255,0.65)';
  ctx.beginPath();ctx.arc(16,-38,2,0,Math.PI*2);ctx.fill();
}

function drawPlayer(){
  if(P.invincible>0&&P.invFlash<100)return;
  ctx.save();
  const bob=Math.sin(P.bob)*2;
  const cx=P.x+P.w/2,cy=P.y+P.h/2;
  ctx.translate(cx,cy+bob);
  if(!P.facingRight)ctx.scale(-1,1);
  if(P.attacking)ctx.rotate(0.07);
  drawSharkManShape(P.attacking);
  ctx.restore();
}

function drawBlast(b){
  ctx.save();
  ctx.globalAlpha=0.85*(b.life/BLIFE);
  const cx=b.x+BW/2,cy=b.y+BH/2;
  ctx.translate(cx,cy);
  ctx.rotate(b.angle||0);
  ctx.shadowColor='#00bcd4';ctx.shadowBlur=16;
  ctx.fillStyle='#0077aa';ctx.beginPath();ctx.ellipse(0,0,BW/2,BH/2,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#00bcd4';ctx.beginPath();ctx.ellipse(-8,0,BW/2-8,BH/2-5,0,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#ffffff88';ctx.beginPath();ctx.ellipse(BW/2-14,0,10,7,0,0,Math.PI*2);ctx.fill();
  ctx.restore();
}

function drawWeed(w){
  ctx.save();
  ctx.globalAlpha=Math.min(1,w.life/600);
  const cx=w.x+WEED_W/2,cy=w.y+WEED_H/2;
  const wobble=Math.sin(w.t*0.009+cx*0.04)*5;
  // stem
  ctx.strokeStyle='#1a7a20';ctx.lineWidth=5;ctx.lineCap='round';
  ctx.beginPath();
  ctx.moveTo(cx,cy+12);
  ctx.quadraticCurveTo(cx+wobble,cy,cx-wobble,cy-12);
  ctx.stroke();
  // fronds
  ctx.fillStyle='#2aaa30';
  ctx.beginPath();ctx.ellipse(cx+wobble*0.5+8,cy-1,10,4,0.5,0,Math.PI*2);ctx.fill();
  ctx.beginPath();ctx.ellipse(cx-wobble*0.5-8,cy+3,10,4,-0.5,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#44cc48';
  ctx.beginPath();ctx.ellipse(cx-wobble*0.3,cy-10,7,3,0.1,0,Math.PI*2);ctx.fill();
  ctx.lineCap='butt';
  ctx.restore();
}

function drawParts(){
  for(const p of parts){
    ctx.save();ctx.globalAlpha=p.life/p.max;
    ctx.fillStyle=p.col;ctx.shadowColor=p.col;ctx.shadowBlur=6;
    ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();ctx.restore();
  }
}

function drawHUD(){
  for(let i=0;i<P.maxHp;i++){
    const tx=20+i*34,ty=16,alive=i<P.hp;
    ctx.save();ctx.fillStyle=alive?'#e8e8e8':'#252525';
    ctx.strokeStyle=alive?'#00e5ff55':'#111';ctx.lineWidth=2;
    ctx.beginPath();ctx.moveTo(tx,ty+36);ctx.lineTo(tx+14,ty);ctx.lineTo(tx+28,ty+36);ctx.closePath();
    ctx.fill();ctx.stroke();
    if(alive){ctx.fillStyle='#aac8cc';ctx.beginPath();ctx.moveTo(tx+4,ty+32);ctx.lineTo(tx+14,ty+8);ctx.lineTo(tx+10,ty+32);ctx.closePath();ctx.fill();}
    ctx.restore();
  }
  for(let i=0;i<5;i++){const ox=20+i*26,oy=60;ctx.save();if(i<heals){ctx.fillStyle='#00e5ff';ctx.shadowColor='#00e5ff';ctx.shadowBlur=10;ctx.beginPath();ctx.arc(ox,oy,9,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;ctx.globalAlpha=0.7;ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(ox-3,oy-3,3,0,Math.PI*2);ctx.fill();}else{ctx.strokeStyle='#00e5ff33';ctx.lineWidth=2;ctx.beginPath();ctx.arc(ox,oy,9,0,Math.PI*2);ctx.stroke();}ctx.restore();}
  ctx.save();ctx.fillStyle='#00e5ff';ctx.font='bold 20px Georgia,serif';
  ctx.textAlign='right';ctx.shadowColor='#00e5ff';ctx.shadowBlur=8;
  ctx.fillText('SCORE  '+String(score).padStart(6,'0'),CW-20,40);ctx.restore();
}

function drawBoss(){
  if(!boss||boss.dead)return;
  ctx.save();
  if(boss.hurtFlash>0)ctx.filter='brightness(8)';
  const cx=boss.x+boss.w/2,cy=boss.y+boss.h/2;
  const bob=Math.sin(boss.bob)*4;
  ctx.translate(cx,cy+bob);
  if(boss.vx<0)ctx.scale(-1,1);

  const flap=Math.sin(boss.bob*2)*0.3;
  ctx.fillStyle='#5aa070';ctx.strokeStyle='#1a4028';ctx.lineWidth=3;
  ctx.save();ctx.translate(-50,25);ctx.rotate(flap);
  ctx.beginPath();ctx.ellipse(0,0,22,14,0.3,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.restore();
  ctx.save();ctx.translate(-50,-25);ctx.rotate(-flap);
  ctx.beginPath();ctx.ellipse(0,0,22,14,-0.3,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.restore();
  ctx.save();ctx.translate(30,30);ctx.rotate(-flap);
  ctx.beginPath();ctx.ellipse(0,0,26,16,0.5,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.restore();
  ctx.save();ctx.translate(30,-30);ctx.rotate(flap);
  ctx.beginPath();ctx.ellipse(0,0,26,16,-0.5,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.restore();

  ctx.fillStyle='#5aa070';
  ctx.beginPath();ctx.moveTo(-60,0);ctx.lineTo(-78,-8);ctx.lineTo(-78,8);ctx.closePath();ctx.fill();ctx.stroke();

  ctx.fillStyle='#3a8050';ctx.strokeStyle='#1a4028';ctx.lineWidth=3;
  ctx.beginPath();ctx.ellipse(-10,0,55,50,0,0,Math.PI*2);ctx.fill();ctx.stroke();
  ctx.fillStyle='#2a6040';
  for(const[sx,sy]of[[-30,-20],[-10,-25],[10,-20],[-25,5],[-5,0],[15,5],[-15,25],[5,25]]){
    ctx.beginPath();ctx.ellipse(sx-10,sy,10,8,0,0,Math.PI*2);ctx.fill();
  }

  ctx.fillStyle='#e8f0c8';
  ctx.beginPath();ctx.ellipse(0,15,30,18,0,0,Math.PI*2);ctx.fill();

  ctx.fillStyle='#5aa070';ctx.strokeStyle='#1a4028';ctx.lineWidth=3;
  ctx.beginPath();ctx.arc(50,0,32,0,Math.PI*2);ctx.fill();ctx.stroke();

  if(boss.blinking&&boss.blinkT<BOSS_BLINK*0.7){
    const glowA=1-(boss.blinkT/BOSS_BLINK);
    ctx.save();ctx.globalAlpha=glowA*0.7;
    const gg=ctx.createRadialGradient(55,-5,0,55,-5,30);
    gg.addColorStop(0,'#ff6a2a');gg.addColorStop(1,'transparent');
    ctx.fillStyle=gg;ctx.beginPath();ctx.arc(55,-5,30,0,Math.PI*2);ctx.fill();
    ctx.restore();
  }

  if(boss.blinking){
    ctx.strokeStyle='#1a4028';ctx.lineWidth=4;ctx.lineCap='round';
    ctx.beginPath();ctx.moveTo(48,-12);ctx.quadraticCurveTo(55,-6,62,-12);ctx.stroke();
    ctx.beginPath();ctx.moveTo(48,8);ctx.quadraticCurveTo(55,14,62,8);ctx.stroke();
    ctx.lineCap='butt';
  }else{
    ctx.fillStyle='#fff';
    ctx.beginPath();ctx.arc(55,-10,14,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(55,12,14,0,Math.PI*2);ctx.fill();
    ctx.strokeStyle='#1a4028';ctx.lineWidth=2;
    ctx.beginPath();ctx.arc(55,-10,14,0,Math.PI*2);ctx.stroke();
    ctx.beginPath();ctx.arc(55,12,14,0,Math.PI*2);ctx.stroke();
    ctx.fillStyle='#000';
    ctx.beginPath();ctx.arc(57,-10,9,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(57,12,9,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#fff';
    ctx.beginPath();ctx.arc(54,-13,3.5,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(54,9,3.5,0,Math.PI*2);ctx.fill();
  }

  ctx.strokeStyle='#1a4028';ctx.lineWidth=2;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(68,18);ctx.quadraticCurveTo(74,22,78,18);ctx.stroke();
  ctx.lineCap='butt';

  ctx.restore();
}
function drawFire(f){
  ctx.save();
  const r=8+Math.sin(f.t*0.02)*1.5;
  ctx.shadowColor='#ff4400';ctx.shadowBlur=14;
  ctx.fillStyle='#ff6a2a';ctx.beginPath();ctx.arc(f.x,f.y,r,0,Math.PI*2);ctx.fill();
  ctx.shadowBlur=0;ctx.fillStyle='#fff0a0';ctx.beginPath();ctx.arc(f.x,f.y,3,0,Math.PI*2);ctx.fill();
  ctx.restore();
}
function drawBossHUD(){
  if(scene!=='boss'||!boss||boss.dead)return;
  const bw=600,bh=18,bx=CW/2-bw/2,by=20;
  ctx.save();
  ctx.fillStyle='#1a1a2e';ctx.fillRect(bx,by,bw,bh);
  const fw=bw*(boss.hp/boss.maxHp);
  const g=ctx.createLinearGradient(bx,0,bx+bw,0);
  g.addColorStop(0,'#ffaa00');g.addColorStop(1,'#ff2a00');
  ctx.fillStyle=g;ctx.fillRect(bx,by,fw,bh);
  ctx.strokeStyle='#ff6a2a';ctx.lineWidth=2;ctx.strokeRect(bx,by,bw,bh);
  ctx.fillStyle='#ff6a2a';ctx.font='bold 16px Georgia,serif';ctx.textAlign='center';
  ctx.shadowColor='#ff6a2a';ctx.shadowBlur=8;
  ctx.fillText('TURTLE',CW/2,by-4);
  ctx.restore();
}

// === TITLE ===
let tbubs=[],titleT=0,blinkT=0,blinkOn=true;
function initTitle(){
  tbubs=[];
  for(let i=0;i<50;i++) tbubs.push({x:Math.random()*CW,y:Math.random()*CH,r:1+Math.random()*2.5,
    vy:-(10+Math.random()*20),vx:(Math.random()-0.5)*8,a:0.2+Math.random()*0.4});
}
function updateTitle(dt){
  titleT+=dt;blinkT+=dt*1000;if(blinkT>500){blinkT=0;blinkOn=!blinkOn;}
  for(const b of tbubs){b.x+=b.vx*dt;b.y+=b.vy*dt;if(b.y+b.r<0){b.y=CH+b.r;b.x=Math.random()*CW;}}
  if(JP['Enter']||JP['Space'])startGame();
}
function drawTitle(t){
  const g=ctx.createLinearGradient(0,0,0,CH);g.addColorStop(0,'#020710');g.addColorStop(1,'#050a14');
  ctx.fillStyle=g;ctx.fillRect(0,0,CW,CH);
  ctx.fillStyle='#0a1628';
  for(let i=0;i<8;i++){const bx=i*140+20+Math.sin(t*0.05+i)*4;const bh=80+i*14;ctx.fillRect(bx,CH-bh,80,bh);}
  for(const b of tbubs){ctx.save();ctx.globalAlpha=b.a;ctx.fillStyle='#c8e8ff';ctx.beginPath();ctx.arc(b.x,b.y,b.r,0,Math.PI*2);ctx.fill();ctx.restore();}
  // shark man silhouette
  ctx.save();ctx.globalAlpha=0.4;ctx.filter='brightness(0.14) saturate(0.2) hue-rotate(190deg)';
  ctx.translate(730,320+Math.sin(t*0.8)*8);ctx.scale(1.4,1.4);
  drawSharkManShape(false);ctx.restore();
  ctx.save();ctx.shadowColor='#ffd700';ctx.shadowBlur=40;ctx.fillStyle='#ffd700';
  ctx.font='bold 88px Georgia,serif';ctx.textAlign='center';ctx.fillText('SHARK MAN',CW/2,185);ctx.restore();
  ctx.save();ctx.fillStyle='#c8d8e8';ctx.font='italic 28px Georgia,serif';ctx.textAlign='center';ctx.fillText('Of the Abyss',CW/2,232);ctx.restore();
  ctx.save();ctx.strokeStyle='#00e5ff33';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(CW/2-200,254);ctx.lineTo(CW/2+200,254);ctx.stroke();ctx.restore();
  if(blinkOn){ctx.save();ctx.fillStyle='#00e5ff';ctx.font='22px Georgia,serif';ctx.textAlign='center';ctx.shadowColor='#00e5ff';ctx.shadowBlur=10;ctx.fillText('PRESS ENTER TO BEGIN',CW/2,420);ctx.restore();}
  ctx.save();ctx.globalAlpha=0.45;ctx.fillStyle='#8899aa';ctx.font='16px Georgia,serif';ctx.textAlign='center';
  ctx.fillText('WASD / ARROW KEYS — Move      W / UP — Jump      SPACE — Shoot',CW/2,462);ctx.restore();
}

// === DEATH ===
let deathA=0,victoryA=0;
function updateDead(dt){
  P.deadTimer-=dt*1000;deathA=Math.min(1,deathA+dt*1.5);
  if(P.deadTimer<=0)startGame();
}
function drawDeath(){
  ctx.save();ctx.globalAlpha=deathA*0.85;ctx.fillStyle='#000';ctx.fillRect(0,0,CW,CH);ctx.restore();
  if(deathA>0.5){
    ctx.save();ctx.globalAlpha=(deathA-0.5)*2;ctx.fillStyle='#cc2200';
    ctx.font='bold 80px Georgia,serif';ctx.textAlign='center';
    ctx.shadowColor='#cc2200';ctx.shadowBlur=30;ctx.fillText('YOU DIED',CW/2,CH/2);ctx.restore();
  }
}

function updateVictory(dt){victoryA=Math.min(1,victoryA+dt*1.2);if(JP['Enter']||JP['Space'])startGame();}
function drawVictory(){
  ctx.save();ctx.globalAlpha=victoryA*0.85;ctx.fillStyle='#000';ctx.fillRect(0,0,CW,CH);ctx.restore();
  if(victoryA>0.3){
    ctx.save();ctx.globalAlpha=(victoryA-0.3)*1.4;
    ctx.fillStyle='#ffd700';ctx.font='bold 96px Georgia,serif';ctx.textAlign='center';
    ctx.shadowColor='#ffd700';ctx.shadowBlur=40;
    ctx.fillText('VICTORY!',CW/2,CH/2-20);
    ctx.shadowBlur=12;ctx.font='24px Georgia,serif';ctx.fillStyle='#c8e8ff';
    ctx.fillText('Final Score  '+String(score).padStart(6,'0'),CW/2,CH/2+30);
    if(blinkOn){ctx.fillStyle='#00e5ff';ctx.font='22px Georgia,serif';
      ctx.fillText('PRESS ENTER TO CONTINUE',CW/2,CH/2+80);}
    ctx.restore();
  }
}

// === INIT ===
function startGame(){
  gs='playing';score=0;deathA=0;victoryA=0;heals=0;kills=0;scene='overworld';portal=null;boss=null;fires.length=0;
  initPlayer();initEnemies();blasts.length=0;parts.length=0;weeds.length=0;
  cam.x=0;cam.shakeT=0;
}
function init(){initBubbles();initTitle();gs='title';}

// === LOOP ===
function loop(ts){
  const dt=Math.min((ts-lastT)/1000,0.05);lastT=ts;
  ctx.clearRect(0,0,CW,CH);

  if(gs==='title'){
    updateTitle(dt);drawTitle(ts/1000);
  } else {
    if(gs==='playing'){updatePlayer(dt);updateEnemies(dt);updateBlasts(dt);updateWeeds(dt);updateBoss(dt);updateFires(dt);updatePortal(dt);updateCam(dt);}
    else if(gs==='victory'){updateVictory(dt);updateCam(dt);}
    else{updateDead(dt);updateCam(dt);}
    updateParts(dt);

    drawBG();drawParallax(cam.x);drawBubbles();
    ctx.save();ctx.translate(-cam.x+cam.shakeX,-cam.shakeY);
    for(const p of getPlats()){if(p.x-cam.x+p.w>-50&&p.x-cam.x<CW+50)drawPlat(p);}
    drawPortal();
    drawParts();
    for(const w of weeds)drawWeed(w);
    for(const b of blasts)drawBlast(b);
    for(const f of fires)drawFire(f);
    drawBoss();
    for(const e of enemies){
      if(!e.dead&&e.x-cam.x+e.w>-50&&e.x-cam.x<CW+50){
        if(e.type==='dolphin')drawDolphin(e);else drawAF(e);
      }
    }
    if(gs==='playing'||gs==='victory'||(gs==='dead'&&deathA<0.9))drawPlayer();
    ctx.restore();

    if(gs==='playing')drawHUD();
    drawBossHUD();
    if(gs==='dead')drawDeath();
    if(gs==='victory')drawVictory();
  }

  clearJP();
  requestAnimationFrame(loop);
}

init();
requestAnimationFrame(ts=>{lastT=ts;requestAnimationFrame(loop);});
</script>
</body>
</html>"""

with open('shark-man.html','w',encoding='utf-8') as f:
    f.write(html)
print('Done:', os.path.getsize('shark-man.html'), 'bytes')
