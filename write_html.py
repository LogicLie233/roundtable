"""Helper script to regenerate index.html with visual upgrades."""
html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>圆桌叙</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
    background: radial-gradient(ellipse at 50% 30%, #141420 0%, #0a0a14 60%, #060610 100%);
    color: #c8c8d0;
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  #particles {
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    pointer-events: none;
    z-index: 0;
  }

  /* ===== 顶栏 (玻璃拟态) ===== */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 20px;
    background: rgba(14,14,24,0.7);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(255,255,255,0.06);
    z-index: 10;
    position: relative;
  }
  .topbar h1 {
    font-size: 16px;
    font-weight: 400;
    letter-spacing: 3px;
    color: #999;
  }
  .topbar .type-row { display: flex; gap: 4px; }
  .type-btn {
    padding: 4px 12px;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    background: rgba(255,255,255,0.03);
    color: #555;
    font-size: 11px;
    cursor: pointer;
    transition: all 0.25s;
  }
  .type-btn.active {
    background: rgba(180,160,100,0.12);
    border-color: rgba(180,160,100,0.3);
    color: #bba880;
  }
  .type-btn:hover { border-color: rgba(255,255,255,0.15); color: #888; }
  .history-toggle {
    padding: 4px 14px;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    background: rgba(255,255,255,0.03);
    color: #555;
    font-size: 11px;
    cursor: pointer;
    transition: all 0.25s;
  }
  .history-toggle:hover { border-color: rgba(255,255,255,0.15); color: #888; }
  .history-toggle.active {
    background: rgba(180,160,100,0.12);
    border-color: rgba(180,160,100,0.3);
    color: #bba880;
  }

  /* ===== 角色卡片行 ===== */
  .char-row {
    display: flex;
    justify-content: center;
    gap: 14px;
    padding: 16px 16px 12px;
    flex-wrap: wrap;
    position: relative;
    z-index: 2;
  }
  .char-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 88px;
    padding: 14px 8px 10px;
    border-radius: 14px;
    background: rgba(18,18,28,0.6);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.05);
    transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
    position: relative;
    overflow: hidden;
  }
  .char-card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 14px;
    opacity: 0;
    transition: opacity 0.4s;
    background: radial-gradient(circle at 50% 0%, rgba(200,170,100,0.08), transparent 70%);
    pointer-events: none;
  }
  .char-card.thinking {
    border-color: rgba(180,160,100,0.2);
    background: rgba(22,22,34,0.7);
    transform: translateY(-2px);
  }
  .char-card.speaking {
    border-color: rgba(200,170,100,0.4);
    background: rgba(26,26,38,0.8);
    box-shadow: 0 0 30px rgba(180,140,80,0.12), 0 0 60px rgba(180,140,80,0.05);
    transform: translateY(-3px);
  }
  .char-card.speaking::before { opacity: 1; }
  .char-card.thinking::before { opacity: 0.6; }
  .char-card.dimmed {
    opacity: 0.35;
    filter: grayscale(0.3);
  }
  .char-avatar {
    width: 44px; height: 44px;
    border-radius: 50%;
    background: rgba(26,26,40,0.8);
    border: 1px solid rgba(255,255,255,0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    margin-bottom: 6px;
    transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
  }
  .char-card.speaking .char-avatar {
    box-shadow: 0 0 20px rgba(200,160,80,0.25);
    border-color: rgba(200,160,80,0.3);
  }
  .char-card.thinking .char-avatar {
    animation: thinkPulse 2s ease-in-out infinite;
  }
  @keyframes thinkPulse {
    0%, 100% { box-shadow: 0 0 4px rgba(180,140,80,0.1); }
    50% { box-shadow: 0 0 16px rgba(180,140,80,0.25); }
  }
  .char-name {
    font-size: 11px;
    color: #666;
    letter-spacing: 1px;
    transition: color 0.3s;
  }
  .char-card.thinking .char-name,
  .char-card.speaking .char-name { color: #bba880; }
  .char-status {
    font-size: 10px;
    color: #3a3a40;
    margin-top: 3px;
    min-height: 14px;
    transition: color 0.3s;
  }
  .char-card.thinking .char-status {
    color: #887744;
    animation: statusPulse 1.6s ease-in-out infinite;
  }
  .char-card.speaking .char-status { color: #aa9944; }
  @keyframes statusPulse {
    0%, 100% { opacity: 0.45; }
    50% { opacity: 0.9; }
  }

  /* ===== 对话区域 ===== */
  .dialogue-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 0 24px;
    max-width: 680px;
    margin: 0 auto;
    width: 100%;
    overflow: hidden;
    position: relative;
    z-index: 2;
  }
  .current-speaker-label {
    font-size: 11px;
    color: #665;
    letter-spacing: 2px;
    margin-bottom: 8px;
    opacity: 0;
    transition: opacity 0.3s;
    text-align: center;
  }
  .current-speaker-label.visible { opacity: 1; }
  .dialogue-box {
    background: rgba(16,16,28,0.7);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 22px 26px;
    min-height: 130px;
    display: flex;
    align-items: center;
    transition: all 0.4s cubic-bezier(0.4,0,0.2,1);
  }
  .dialogue-box.active {
    border-color: rgba(180,160,100,0.25);
    box-shadow: inset 0 0 60px rgba(180,140,80,0.03), 0 0 30px rgba(180,140,80,0.05);
  }
  .dialogue-text {
    font-size: 15px;
    line-height: 1.9;
    color: #bbb;
    letter-spacing: 0.3px;
    animation: fadeUp 0.5s ease;
  }
  .dialogue-placeholder {
    color: #333;
    font-size: 14px;
    text-align: center;
    width: 100%;
    line-height: 1.7;
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* ===== 底部输入 ===== */
  .bottom-bar {
    padding: 12px 16px 18px;
    background: rgba(14,14,24,0.7);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-top: 1px solid rgba(255,255,255,0.06);
    position: relative;
    z-index: 2;
  }
  .input-row {
    display: flex;
    gap: 10px;
    max-width: 680px;
    margin: 0 auto;
  }
  .input-row textarea {
    flex: 1;
    background: rgba(20,20,32,0.7);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    color: #aaa;
    padding: 12px 16px;
    font-size: 13px;
    font-family: inherit;
    resize: none;
    height: 52px;
    outline: none;
    transition: border-color 0.25s, background 0.25s;
  }
  .input-row textarea:focus {
    border-color: rgba(180,160,100,0.3);
    background: rgba(24,24,40,0.8);
  }
  .input-row textarea::placeholder { color: #3a3a40; }
  .submit-btn {
    padding: 0 22px;
    background: rgba(30,30,44,0.7);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    color: #888;
    font-size: 13px;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.25s;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
  }
  .submit-btn:hover {
    background: rgba(40,40,58,0.8);
    border-color: rgba(200,170,100,0.3);
    color: #bba880;
  }
  .submit-btn:disabled { opacity: 0.25; cursor: not-allowed; }

  /* ===== 历史面板 ===== */
  .history-overlay {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.65);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    z-index: 100;
    display: none;
    justify-content: center;
    align-items: flex-end;
  }
  .history-overlay.open { display: flex; }
  .history-panel {
    width: 100%;
    max-width: 680px;
    max-height: 70vh;
    background: rgba(12,12,24,0.95);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px 18px 0 0;
    overflow-y: auto;
    padding: 22px;
    animation: slideUp 0.35s cubic-bezier(0.4,0,0.2,1);
  }
  @keyframes slideUp {
    from { transform: translateY(100%); }
    to { transform: translateY(0); }
  }
  .history-panel h3 {
    font-size: 13px;
    color: #555;
    font-weight: 400;
    margin-bottom: 18px;
    letter-spacing: 2px;
    text-align: center;
  }
  .history-item {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
    padding-bottom: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    animation: fadeUp 0.3s ease;
  }
  .history-avatar {
    width: 34px; height: 34px;
    border-radius: 50%;
    background: rgba(26,26,40,0.8);
    border: 1px solid rgba(255,255,255,0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
  }
  .history-body { flex: 1; min-width: 0; }
  .history-name {
    font-size: 11px;
    color: #665;
    margin-bottom: 4px;
  }
  .history-text {
    font-size: 13px;
    line-height: 1.7;
    color: #999;
  }
  .history-close {
    display: block;
    margin: 18px auto 0;
    padding: 7px 24px;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    background: rgba(255,255,255,0.03);
    color: #666;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .history-close:hover { border-color: rgba(255,255,255,0.2); color: #999; }

  @media (max-width: 600px) {
    .char-card { width: 66px; padding: 12px 4px 8px; }
    .char-avatar { width: 36px; height: 36px; font-size: 18px; }
    .char-name { font-size: 10px; }
    .dialogue-text { font-size: 13px; }
    .dialogue-box { padding: 16px 18px; }
    .char-row { gap: 6px; }
  }
</style>
</head>
<body>

<canvas id="particles"></canvas>

<div class="topbar">
  <h1>圆桌叙</h1>
  <div class="type-row">
    <button class="type-btn active" onclick="selectType(this,'other')">不限</button>
    <button class="type-btn" onclick="selectType(this,'lover')">恋人</button>
    <button class="type-btn" onclick="selectType(this,'friend')">朋友</button>
    <button class="type-btn" onclick="selectType(this,'family')">家人</button>
  </div>
  <button class="history-toggle" id="historyBtn" onclick="toggleHistory()" disabled>记录</button>
</div>

<div class="char-row" id="charRow">
  <div class="char-card" id="card-aemeath" data-role="aemeath" data-name="爱弥斯">
    <div class="char-avatar">&#9734;</div>
    <div class="char-name">爱弥斯</div>
    <div class="char-status"></div>
  </div>
  <div class="char-card" id="card-freud" data-role="freud" data-name="弗洛伊德">
    <div class="char-avatar">&#10004;</div>
    <div class="char-name">弗洛伊德</div>
    <div class="char-status"></div>
  </div>
  <div class="char-card" id="card-adler" data-role="adler" data-name="阿德勒">
    <div class="char-avatar">&#9651;</div>
    <div class="char-name">阿德勒</div>
    <div class="char-status"></div>
  </div>
  <div class="char-card" id="card-lacan" data-role="lacan" data-name="拉康">
    <div class="char-avatar">&#9675;</div>
    <div class="char-name">拉康</div>
    <div class="char-status"></div>
  </div>
  <div class="char-card" id="card-jung" data-role="jung" data-name="荣格">
    <div class="char-avatar">&#9681;</div>
    <div class="char-name">荣格</div>
    <div class="char-status"></div>
  </div>
</div>

<div class="dialogue-area">
  <div class="current-speaker-label" id="speakerLabel"></div>
  <div class="dialogue-box" id="dialogueBox">
    <div class="dialogue-placeholder">
      写下你的故事<br>五位倾听者会在圆桌旁依次回应
    </div>
  </div>
</div>

<div class="bottom-bar">
  <div class="input-row">
    <textarea id="userInput" placeholder="说说让你烦恼的事……" maxlength="2000"></textarea>
    <button class="submit-btn" id="submitBtn" onclick="startChat()">开始圆桌</button>
  </div>
</div>

<div class="history-overlay" id="historyOverlay" onclick="if(event.target===this) toggleHistory()">
  <div class="history-panel" id="historyPanel">
    <h3>· 圆桌记录 ·</h3>
    <div id="historyContent"></div>
    <button class="history-close" onclick="toggleHistory()">收起</button>
  </div>
</div>

<script>
  let currentType = "other";
  let isAnimating = false;
  let allMessages = [];

  const PARTICIPANTS = [
    { role: "aemeath", name: "爱弥斯" },
    { role: "freud", name: "弗洛伊德" },
    { role: "adler", name: "阿德勒" },
    { role: "lacan", name: "拉康" },
    { role: "jung", name: "荣格" },
    { role: "aemeath", name: "爱弥斯" },
  ];

  /* 雨窗背景 */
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
      // 雨滴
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
      // 水痕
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
      // 随机生成水痕
      if(Math.random() < 0.02){ addStreak(); }
      requestAnimationFrame(draw);
    }

    resize();
    initDrops(Math.min(80, Math.floor(w * h / 12000)));
    draw();
    window.addEventListener("resize", function(){ resize(); initDrops(Math.min(80, Math.floor(w * h / 12000))); });
  })();

  function selectType(btn, type) {
    document.querySelectorAll(".type-btn").forEach(function(b){ b.classList.remove("active"); });
    btn.classList.add("active");
    currentType = type;
  }

  function setCharState(role, state) {
    var card = document.getElementById("card-" + role);
    if (!card) return;
    card.className = "char-card";
    if (state === "thinking") card.classList.add("thinking");
    if (state === "speaking") card.classList.add("speaking");
    if (state === "idle") card.classList.add("dimmed");
    card.querySelector(".char-status").textContent =
      state === "thinking" ? "思考中..." : state === "speaking" ? "发言中" : "";
  }

  function clearCharStates() {
    document.querySelectorAll(".char-card").forEach(function(card){
      card.className = "char-card";
      card.querySelector(".char-status").textContent = "";
    });
  }

  function showDialogue(name, text) {
    document.getElementById("speakerLabel").textContent = name;
    document.getElementById("speakerLabel").classList.add("visible");
    var box = document.getElementById("dialogueBox");
    box.classList.add("active");
    box.innerHTML = '<div class="dialogue-text">' + escapeHtml(text) + '</div>';
  }

  function showPlaceholder() {
    document.getElementById("speakerLabel").classList.remove("visible");
    var box = document.getElementById("dialogueBox");
    box.classList.remove("active");
    box.innerHTML = '<div class="dialogue-placeholder">写下你的故事<br>五位倾听者会在圆桌旁依次回应</div>';
  }

  function toggleHistory() {
    var overlay = document.getElementById("historyOverlay");
    var btn = document.getElementById("historyBtn");
    if (overlay.classList.contains("open")) {
      overlay.classList.remove("open");
      btn.classList.remove("active");
    } else {
      renderHistory();
      overlay.classList.add("open");
      btn.classList.add("active");
    }
  }

  function renderHistory() {
    var c = document.getElementById("historyContent");
    c.innerHTML = "";
    allMessages.forEach(function(msg){
      var el = document.createElement("div");
      el.className = "history-item";
      el.innerHTML = '<div class="history-avatar">' + getAvatarChar(msg.role) + '</div>' +
        '<div class="history-body"><div class="history-name">' + msg.name + '</div>' +
        '<div class="history-text">' + escapeHtml(msg.text) + '</div></div>';
      c.appendChild(el);
    });
  }

  function getAvatarChar(role) {
    var map = { aemeath: "\u2606", freud: "\u2714", adler: "\u25B3", lacan: "\u25CB", jung: "\u25D1" };
    return map[role] || "\u25CF";
  }

  async function startChat() {
    if (isAnimating) return;
    var input = document.getElementById("userInput");
    var btn = document.getElementById("submitBtn");
    var text = input.value.trim();
    if (!text) return;

    isAnimating = true;
    input.disabled = true;
    btn.disabled = true;
    btn.textContent = "进行中...";
    document.getElementById("historyBtn").disabled = false;
    allMessages = [];
    clearCharStates();
    showPlaceholder();

    try {
      for (var step = 0; step < 6; step++) {
        var p = PARTICIPANTS[step];
        setCharState(p.role, "thinking");
        document.querySelectorAll(".char-card").forEach(function(card){
          if (card.dataset.role !== p.role) card.classList.add("dimmed");
        });
        btn.textContent = "第" + (step+1) + "/6 轮";

        var resp = await fetch("/api/speak", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            step: step,
            message: text,
            type: currentType,
            history: allMessages.map(function(m){ return { role: m.role, name: m.name, text: m.text }; }),
          }),
        });

        if (!resp.ok) {
          var err = await resp.json();
          throw new Error(err.error || "调用失败");
        }

        var data = await resp.json();
        if (data.done) break;

        var msg = { role: data.role, name: data.name, text: data.text, avatar: getAvatarChar(data.role) };
        allMessages.push(msg);

        clearCharStates();
        setCharState(p.role, "speaking");
        document.querySelectorAll(".char-card").forEach(function(card){
          if (card.dataset.role !== p.role) card.classList.add("dimmed");
        });
        showDialogue(msg.name, msg.text);

        var dur = Math.max(2000, Math.min(8000, msg.text.length * 60));
        await new Promise(function(r){ setTimeout(r, dur); });

        if (!data.is_last) {
          setCharState(p.role, "idle");
          await new Promise(function(r){ setTimeout(r, 400); });
        }
      }
      await new Promise(function(r){ setTimeout(r, 1000); });
      clearCharStates();
    } catch (e) {
      clearCharStates();
      showDialogue("系统", e.message || "连接失败");
    }

    showPlaceholder();
    input.disabled = false;
    btn.disabled = false;
    btn.textContent = "开始圆桌";
    input.value = "";
    input.focus();
    isAnimating = false;
  }

  function escapeHtml(s) { return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }

  document.addEventListener("keydown", function(e){
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); startChat(); }
  });
</script>

</body>
</html>"""

with open("D:/vibecoding/roundtable/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html)
print("index.html 已更新")
