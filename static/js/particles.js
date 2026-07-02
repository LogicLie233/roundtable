/* ===== 圆桌叙 - 雨窗粒子背景 ===== */
(function(){
  const canvas = document.getElementById("particles");
  const ctx = canvas.getContext("2d");
  let drops = [], streaks = [];
  let w, h;

  function resize(){
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
  }

  function initDrops(count){
    drops = [];
    for(let i=0;i<count;i++){
      drops.push({
        x: Math.random() * w,
        y: Math.random() * h,
        len: Math.random() * 14 + 6,
        speed: Math.random() * 6 + 4,
        opacity: Math.random() * 0.25 + 0.08,
      });
    }
  }

  function addStreak(){
    streaks.push({
      x: Math.random() * w,
      y: 0,
      len: Math.random() * 50 + 30,
      speed: Math.random() * 2 + 1,
      opacity: Math.random() * 0.3 + 0.15,
      life: 0,
      maxLife: Math.random() * 120 + 60,
    });
  }

  function draw(){
    ctx.clearRect(0,0,w,h);
    drops.forEach(function(d){
      d.y += d.speed;
      if(d.y > h + d.len){ d.y = -d.len; d.x = Math.random() * w; }
      ctx.beginPath();
      ctx.moveTo(d.x, d.y);
      ctx.lineTo(d.x - 0.5, d.y + d.len);
      ctx.strokeStyle = "rgba(200,210,220," + d.opacity + ")";
      ctx.lineWidth = 0.8;
      ctx.stroke();
    });
    streaks.forEach(function(s, i){
      s.y += s.speed;
      s.life++;
      var alpha = s.opacity;
      if(s.life > s.maxLife * 0.7){ alpha = s.opacity * (1 - (s.life - s.maxLife * 0.7)/(s.maxLife * 0.3)); }
      if(s.life >= s.maxLife){ streaks.splice(i,1); return; }
      ctx.beginPath();
      ctx.moveTo(s.x, s.y);
      ctx.lineTo(s.x, s.y + s.len);
      ctx.strokeStyle = "rgba(200,210,220," + alpha + ")";
      ctx.lineWidth = 1.2;
      ctx.stroke();
    });
    if(Math.random() < 0.02){ addStreak(); }
    requestAnimationFrame(draw);
  }

  resize();
  initDrops(Math.min(80, Math.floor(w * h / 12000)));
  draw();
  window.addEventListener("resize", function(){ resize(); initDrops(Math.min(80, Math.floor(w * h / 12000))); });
})();
