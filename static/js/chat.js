/* ===== 圆桌叙 - 对话控制逻辑 ===== */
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
  var map = { aemeath: "\u2606", freud: "\u2714", adler: "\u25B3", lacan: "\u25CB", jung: "\u25A1" };
  return map[role] || "\u25CB";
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

    // 保存对话记录到 localStorage，然后跳转到分析页
    localStorage.setItem('roundtable_conversation', JSON.stringify({
      message: text,
      type: currentType,
      conversation: allMessages,
    }));

    // 短暂停留后跳转到七维分析
    isAnimating = false;
    document.getElementById("submitBtn").textContent = "分析中...";
    await new Promise(function(r){ setTimeout(r, 1500); });
    window.location.href = '/analysis';
    return;
  } catch (e) {
    clearCharStates();
    showDialogue("系统", e.message || "连接失败");
  }

    showPlaceholder();
    input.disabled = false;
    btn.disabled = false;
    btn.textContent = "开始圆桌";
    if (isAnimating) { input.value = ""; }
    input.focus();
    isAnimating = false;
  }

function escapeHtml(s) { return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }

document.addEventListener("keydown", function(e){
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); startChat(); }
});
