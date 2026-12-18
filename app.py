<!DOCTYPE html>
<html lang="hu" translate="no">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="google" content="notranslate" />
  <title>Cosmic AI</title>
  <script src="https://accounts.google.com/gsi/client" async defer></script>
  <style>
    :root {
      --bg: #070812;
      --sidebar: #0b0d1b;
      --panel: #12152a;
      --border: rgba(255, 255, 255, 0.08);
      --text: #eef0ff;
      --muted: #98a0c8;
      --accent1: #4f6cff;
      --accent2: #a855f7;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    html, body {
      height: 100%;
      width: 100%;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      overflow: hidden;
    }

    .app {
      display: flex;
      height: 100dvh;
      width: 100vw;
      position: relative;
      overflow: hidden;
      background:
        radial-gradient(900px 500px at 80% -10%, rgba(168, 85, 247, 0.14), transparent 60%),
        radial-gradient(700px 450px at 15% 110%, rgba(79, 108, 255, 0.14), transparent 60%),
        var(--bg);
    }

    .sidebar {
      width: 64px;
      background: var(--sidebar);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      padding: 14px 10px;
      gap: 10px;
      flex-shrink: 0;
      transition: width 0.22s ease, transform 0.25s ease, padding 0.22s ease;
      z-index: 30;
      overflow: hidden;
      align-items: center;
    }

    .sidebar-top {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding-bottom: 10px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      width: 100%;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 700;
      font-size: 1.05rem;
      min-width: 0;
    }

    .brand img {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      object-fit: cover;
      border: 1px solid rgba(168, 85, 247, 0.6);
      flex-shrink: 0;
    }

    .sidebar-toggle {
      display: none;
      background: transparent;
      border: 1px solid transparent;
      color: var(--muted);
      border-radius: 8px;
      width: 34px;
      height: 34px;
      place-items: center;
      cursor: pointer;
      font-size: 1.1rem;
      flex-shrink: 0;
    }

    .sidebar .label {
      display: none;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .btn-new {
      background: linear-gradient(135deg, var(--accent1), var(--accent2));
      color: white;
      border: none;
      border-radius: 10px;
      padding: 10px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      width: 42px;
      height: 42px;
      white-space: nowrap;
      flex-shrink: 0;
    }

    .history-list {
      flex: 1;
      overflow-y: auto;
      display: none;
      flex-direction: column;
      gap: 6px;
      padding-right: 2px;
    }

    .history-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      padding: 8px 10px;
      border-radius: 9px;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid transparent;
      color: var(--muted);
      font-size: 0.85rem;
      cursor: pointer;
    }

    .history-item:hover { background: rgba(255, 255, 255, 0.06); color: var(--text); }
    .history-item.active {
      background: rgba(168, 85, 247, 0.16);
      border-color: rgba(168, 85, 247, 0.45);
      color: var(--text);
    }

    .history-title {
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      flex: 1;
    }

    .history-del {
      background: transparent;
      border: none;
      color: var(--muted);
      cursor: pointer;
      font-size: 0.85rem;
      padding: 2px 5px;
      border-radius: 6px;
    }
    .history-del:hover { color: #fca5a5; background: rgba(255,255,255,0.06); }

    .sidebar-footer {
      margin-top: auto;
      width: 100%;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
      padding-top: 10px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      align-items: center;
    }

    .user-box {
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
      padding: 6px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.04);
    }

    .user-box img {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      object-fit: cover;
      flex-shrink: 0;
    }

    .user-meta {
      display: none;
      min-width: 0;
      flex: 1;
    }

    .user-name {
      font-size: 0.85rem;
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .user-email {
      font-size: 0.72rem;
      color: var(--muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .btn-logout {
      display: none;
      background: transparent;
      border: 1px solid var(--border);
      color: var(--muted);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 0.8rem;
      cursor: pointer;
      width: 100%;
    }

    .btn-logout:hover { color: var(--text); background: rgba(255,255,255,0.05); }

    @media (min-width: 769px) {
      .sidebar:hover {
        width: 260px;
        padding: 14px 12px;
        align-items: stretch;
      }
      .sidebar:hover .sidebar-top { justify-content: flex-start; }
      .sidebar:hover .label,
      .sidebar:hover .history-list,
      .sidebar:hover .user-meta,
      .sidebar:hover .btn-logout { display: flex; }
      .sidebar:hover .user-meta,
      .sidebar:hover .btn-logout { display: block; }
      .sidebar:hover .btn-new { justify-content: flex-start; width: 100%; padding: 10px 12px; }
    }

    .overlay {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.6);
      z-index: 20;
    }
    .overlay.open { display: block; }

    .main {
      flex: 1;
      display: flex;
      flex-direction: column;
      min-width: 0;
      height: 100%;
      position: relative;
    }

    .mobile-header {
      display: none;
      align-items: center;
      justify-content: space-between;
      padding: 10px 14px;
      background: rgba(11, 13, 27, 0.9);
      border-bottom: 1px solid var(--border);
      flex-shrink: 0;
      z-index: 10;
    }

    .icon-btn {
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 0.95rem;
      cursor: pointer;
    }

    .chat {
      flex: 1;
      overflow-y: auto;
      padding: 24px 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      -webkit-overflow-scrolling: touch;
    }

    .hero {
      margin: auto;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
      padding: 20px;
    }

    .hero img {
      width: 96px;
      height: 96px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid rgba(168, 85, 247, 0.7);
      box-shadow: 0 0 32px rgba(124, 58, 237, 0.35);
    }

    .hero h1 { font-size: 1.7rem; letter-spacing: -0.02em; }

    .badge {
      font-size: 0.8rem;
      color: #c4b5fd;
      background: rgba(168, 85, 247, 0.14);
      border: 1px solid rgba(168, 85, 247, 0.3);
      padding: 4px 12px;
      border-radius: 999px;
    }

    .msg {
      display: flex;
      gap: 10px;
      max-width: 820px;
      width: 100%;
      margin: 0 auto;
      align-items: flex-start;
    }

    .msg.user { justify-content: flex-end; }

    .msg img.avatar {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      object-fit: cover;
      border: 1px solid rgba(168, 85, 247, 0.5);
      flex-shrink: 0;
    }

    .bubble {
      padding: 11px 14px;
      border-radius: 14px;
      line-height: 1.5;
      font-size: 0.96rem;
      max-width: 80%;
      white-space: pre-wrap;
      word-wrap: break-word;
    }

    .msg.user .bubble {
      background: linear-gradient(135deg, var(--accent1), var(--accent2));
      color: white;
      border-bottom-right-radius: 4px;
    }

    .msg.ai .bubble {
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--text);
      border-bottom-left-radius: 4px;
    }

    .composer-wrap {
      padding: 12px 14px calc(12px + env(safe-area-inset-bottom));
      border-top: 1px solid var(--border);
      background: rgba(7, 8, 18, 0.85);
      backdrop-filter: blur(10px);
      flex-shrink: 0;
    }

    .composer {
      max-width: 820px;
      margin: 0 auto;
      display: flex;
      gap: 8px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 6px 6px 6px 12px;
      align-items: center;
    }

    .composer input {
      flex: 1;
      min-width: 0;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text);
      font-size: 1rem;
      padding: 8px 4px;
    }

    .composer button {
      background: linear-gradient(135deg, var(--accent1), var(--accent2));
      color: white;
      border: none;
      border-radius: 10px;
      padding: 10px 16px;
      font-weight: 600;
      cursor: pointer;
      flex-shrink: 0;
    }

    .composer button:disabled { opacity: 0.55; cursor: not-allowed; }

    /* Bal felső spirális galaxis és jobb oldali csillagok a belépő képernyőn */
    .auth-gate {
      position: fixed;
      inset: 0;
      z-index: 60;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      background:
        radial-gradient(900px 500px at 80% -10%, rgba(168, 85, 247, 0.14), transparent 60%),
        radial-gradient(700px 450px at 15% 110%, rgba(79, 108, 255, 0.14), transparent 60%),
        var(--bg);
      overflow: hidden;
    }

    .auth-gate.hidden {
      display: none;
    }

    .auth-galaxy {
      position: absolute;
      left: -170px;
      top: -170px;
      width: 560px;
      height: 560px;
      border-radius: 50%;
      background:
        radial-gradient(circle at 52% 52%, rgba(255, 250, 230, 0.42), rgba(56, 189, 248, 0.22) 26%, transparent 56%),
        conic-gradient(from 35deg, rgba(236, 72, 153, 0.42), rgba(59, 130, 246, 0.58), rgba(168, 85, 247, 0.55), rgba(244, 63, 94, 0.35), rgba(59, 130, 246, 0.58)),
        linear-gradient(155deg, rgba(224, 242, 254, 0.36) 0%, rgba(129, 140, 248, 0.14) 48%, transparent 72%);
      filter: blur(22px);
      opacity: 0.92;
      pointer-events: none;
      animation: galaxySpin 48s linear infinite;
      -webkit-mask-image: radial-gradient(circle at 52% 52%, #000 32%, rgba(0,0,0,0.72) 62%, transparent 82%);
      mask-image: radial-gradient(circle at 52% 52%, #000 32%, rgba(0,0,0,0.72) 62%, transparent 82%);
    }

    .auth-galaxy::after {
      content: "";
      position: absolute;
      left: 46%;
      top: -12%;
      width: 140px;
      height: 66%;
      transform: rotate(22deg);
      background: linear-gradient(180deg, rgba(224, 242, 254, 0.5), rgba(168, 85, 247, 0.18) 65%, transparent 100%);
      filter: blur(18px);
      pointer-events: none;
    }

    .auth-stars {
      position: absolute;
      inset: 0;
      pointer-events: none;
      background-image:
        radial-gradient(1.5px 1.5px at 78% 18%, rgba(255,255,255,0.9), transparent),
        radial-gradient(2px 2px at 88% 34%, rgba(196,181,253,0.95), transparent),
        radial-gradient(1.2px 1.2px at 72% 48%, rgba(255,255,255,0.75), transparent),
        radial-gradient(2.2px 2.2px at 93% 62%, rgba(147,197,253,0.9), transparent),
        radial-gradient(1.4px 1.4px at 82% 76%, rgba(255,255,255,0.85), transparent),
        radial-gradient(1.8px 1.8px at 66% 84%, rgba(233,213,255,0.8), transparent),
        radial-gradient(1px 1px at 95% 22%, rgba(255,255,255,0.7), transparent),
        radial-gradient(1.5px 1.5px at 61% 28%, rgba(255,255,255,0.65), transparent);
      animation: starsTwinkle 5s ease-in-out infinite alternate;
    }

    @keyframes galaxySpin {
      from { transform: rotate(0deg) scale(1); }
      to { transform: rotate(360deg) scale(1.04); }
    }

    @keyframes starsTwinkle {
      0% { opacity: 0.65; }
      100% { opacity: 1; }
    }

    .auth-perks {
      position: fixed;
      left: 28px;
      bottom: 24px;
      z-index: 62;
      max-width: 380px;
      background: transparent;
      border: none;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 0.88rem;
      color: var(--muted);
      line-height: 1.45;
      text-shadow: 0 2px 12px rgba(0, 0, 0, 0.85);
      pointer-events: none;
    }
    .auth-perks strong { color: var(--text); font-weight: 600; }

    .auth-card {
      position: relative;
      z-index: 61;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 28px 24px;
      max-width: 380px;
      width: 100%;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 14px;
    }

    .auth-card img {
      width: 72px;
      height: 72px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid rgba(168, 85, 247, 0.7);
    }

    .auth-card p { color: var(--muted); font-size: 0.92rem; line-height: 1.45; }

    .btn-google-fallback {
      width: 100%;
      background: linear-gradient(135deg, var(--accent1), var(--accent2));
      color: white;
      border: none;
      border-radius: 999px;
      padding: 13px 18px;
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(124, 58, 237, 0.35);
    }
    .btn-google-fallback:hover { filter: brightness(1.06); }

    .auth-error { color: #fca5a5; font-size: 0.84rem; min-height: 18px; }

    @media (max-width: 768px) {
      .sidebar {
        position: fixed;
        top: 0; left: 0; bottom: 0;
        width: 260px;
        padding: 14px 12px;
        align-items: stretch;
        transform: translateX(-100%);
      }
      .sidebar.open { transform: translateX(0); }
      .sidebar .sidebar-top { justify-content: space-between; }
      .sidebar .label,
      .sidebar .history-list,
      .sidebar .user-meta,
      .sidebar .btn-logout { display: flex; }
      .sidebar .user-meta,
      .sidebar .btn-logout { display: block; }
      .sidebar .btn-new { width: 100%; justify-content: flex-start; padding: 10px 12px; }
      .sidebar-toggle { display: grid; }
      .mobile-header { display: flex; }
      .chat { padding: 16px 12px; }
      .bubble { max-width: 85%; font-size: 0.95rem; }
    }
  </style>
</head>
<body>
  <div class="auth-gate" id="authGate">
    <div class="auth-galaxy" aria-hidden="true"></div>
    <div class="auth-stars" aria-hidden="true"></div>
    <div class="auth-card">
      <img src="/avatar.png" alt="Cosmic AI" onerror="this.style.display='none'" />
      <h2>Cosmic AI</h2>
      <p>Nyomd meg a gombot, és válaszd ki a Google-fiókodat a belépéshez.</p>
      <button class="btn-google-fallback" id="googleLoginBtn" type="button">
        Bejelentkezés Google-fiókkal
      </button>
      <div class="auth-error" id="authError"></div>
    </div>
    <div class="auth-perks" aria-label="Miért jó a Cosmic AI">
      <div><strong>Gyors magyar válaszok:</strong> azonnal segít tanulásban, ötletelésben és kérdésekben.</div>
      <div><strong>Saját fiók és előzmények:</strong> a beszélgetéseid külön maradnak a Google-profilodhoz.</div>
      <div><strong>Bárhonnan elérhető:</strong> telefonon és gépen is ugyanazt a letisztult élményt adja.</div>
    </div>
  </div>

  <div class="app">
    <div class="overlay" id="overlay"></div>

    <aside class="sidebar" id="sidebar">
      <div class="sidebar-top">
        <div class="brand">
          <img src="/avatar.png" alt="Cosmic AI" onerror="this.style.display='none'" />
          <span class="label">Cosmic AI</span>
        </div>
        <button class="sidebar-toggle" id="sidebarToggle" type="button" title="Bezárás">✕</button>
      </div>

      <button class="btn-new" id="newChat" type="button">
        <span>＋</span>
        <span class="label">Új csevegés</span>
      </button>

      <div class="history-list" id="historyList"></div>

      <div class="sidebar-footer">
        <div class="user-box" id="userBox">
          <img id="userAvatar" src="/avatar.png" alt="Profil" />
          <div class="user-meta">
            <div class="user-name" id="userName">Vendég</div>
            <div class="user-email" id="userEmail"></div>
          </div>
        </div>
        <button class="btn-logout" id="logoutBtn" type="button">Kijelentkezés</button>
      </div>
    </aside>

    <main class="main">
      <header class="mobile-header">
        <button class="icon-btn" id="menuBtn" type="button">☰</button>
        <div style="font-weight:700;">Cosmic AI</div>
        <button class="icon-btn" id="newChatMobile" type="button">＋ Új</button>
      </header>

      <section class="chat" id="chat">
        <div class="hero" id="hero">
          <img src="/avatar.png" alt="Cosmic AI" onerror="this.style.display='none'" />
          <h1>Cosmic AI</h1>
          <div class="badge">Online · Cosmic AI v1.1</div>
        </div>
      </section>

      <div class="composer-wrap">
        <form class="composer" id="form">
          <input id="input" type="text" placeholder="Írj egy üzenetet..." autocomplete="off" />
          <button id="sendBtn" type="submit">Küldés</button>
        </form>
      </div>
    </main>
  </div>

  <script>
    const authGate = document.getElementById("authGate");
    const authError = document.getElementById("authError");
    const googleLoginBtn = document.getElementById("googleLoginBtn");
    const historyListEl = document.getElementById("historyList");
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("overlay");
    const menuBtn = document.getElementById("menuBtn");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const newChat = document.getElementById("newChat");
    const newChatMobile = document.getElementById("newChatMobile");
    const logoutBtn = document.getElementById("logoutBtn");
    const chat = document.getElementById("chat");
    const form = document.getElementById("form");
    const input = document.getElementById("input");
    const sendBtn = document.getElementById("sendBtn");

    let currentUser = null;
    let sessions = [];
    let activeSessionId = null;
    let googleClientId = "";
    let tokenClient = null;
    let isSigningIn = false;

    function storageKey() {
      return currentUser ? `cosmic_sessions_${currentUser.id}` : null;
    }

    function activeSession() {
      return sessions.find((s) => s.id === activeSessionId) || null;
    }

    function saveSessions() {
      const key = storageKey();
      if (key) localStorage.setItem(key, JSON.stringify(sessions));
    }

    function createNewSession(switchTo = true) {
      const session = {
        id: "s_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6),
        title: "Új csevegés",
        messages: []
      };
      sessions.unshift(session);
      if (switchTo) activeSessionId = session.id;
      saveSessions();
      renderHistoryList();
      renderMessages();
      return session;
    }

    function renderHistoryList() {
      historyListEl.innerHTML = "";
      for (const s of sessions) {
        const item = document.createElement("div");
        item.className = "history-item" + (s.id === activeSessionId ? " active" : "");

        const title = document.createElement("span");
        title.className = "history-title";
        title.textContent = s.title || "Új csevegés";
        title.addEventListener("click", () => {
          activeSessionId = s.id;
          renderHistoryList();
          renderMessages();
          if (isMobile()) toggleMenu(false);
        });

        const del = document.createElement("button");
        del.className = "history-del";
        del.type = "button";
        del.title = "Törlés";
        del.textContent = "🗑";
        del.addEventListener("click", (e) => {
          e.stopPropagation();
          sessions = sessions.filter((x) => x.id !== s.id);
          if (!sessions.length) {
            createNewSession(true);
          } else {
            if (activeSessionId === s.id) activeSessionId = sessions[0].id;
            saveSessions();
            renderHistoryList();
            renderMessages();
          }
        });

        item.appendChild(title);
        item.appendChild(del);
        historyListEl.appendChild(item);
      }
    }

    function renderMessages() {
      const s = activeSession();
      const msgs = s ? s.messages : [];
      chat.innerHTML = "";
      if (!msgs.length) {
        chat.innerHTML = `
          <div class="hero" id="hero">
            <img src="/avatar.png" alt="Cosmic AI" onerror="this.style.display='none'" />
            <h1>Cosmic AI</h1>
            <div class="badge">Online · Cosmic AI v1.1</div>
          </div>`;
        return;
      }
      for (const m of msgs) {
        appendBubble(m.role, m.text);
      }
    }

    function appendBubble(role, text) {
      const hero = document.getElementById("hero");
      if (hero) hero.remove();

      const row = document.createElement("div");
      row.className = "msg " + role;

      if (role === "ai") {
        const img = document.createElement("img");
        img.src = "/avatar.png";
        img.className = "avatar";
        img.alt = "AI";
        img.onerror = () => { img.style.display = "none"; };
        row.appendChild(img);
      }

      const bubble = document.createElement("div");
      bubble.className = "bubble";
      bubble.textContent = text;
      row.appendChild(bubble);

      chat.appendChild(row);
      chat.scrollTop = chat.scrollHeight;
      return bubble;
    }

    function setUser(user) {
      currentUser = user;
      if (user) {
        localStorage.setItem("cosmic_user", JSON.stringify(user));
        document.getElementById("userName").textContent = user.name || "Felhasználó";
        document.getElementById("userEmail").textContent = user.email || "";
        if (user.picture) document.getElementById("userAvatar").src = user.picture;
        authGate.classList.add("hidden");

        const saved = localStorage.getItem(storageKey());
        sessions = saved ? JSON.parse(saved) : [];
        if (!Array.isArray(sessions) || !sessions.length) {
          createNewSession(true);
        } else {
          activeSessionId = sessions[0].id;
          renderHistoryList();
          renderMessages();
        }
      } else {
        localStorage.removeItem("cosmic_user");
        sessions = [];
        activeSessionId = null;
        historyListEl.innerHTML = "";
        chat.innerHTML = `
          <div class="hero" id="hero">
            <img src="/avatar.png" alt="Cosmic AI" onerror="this.style.display='none'" />
            <h1>Cosmic AI</h1>
            <div class="badge">Online · Cosmic AI v1.1</div>
          </div>`;
        authGate.classList.remove("hidden");
      }
    }

    async function handleAccessToken(accessToken) {
      authError.textContent = "";
      authError.style.color = "#93c5fd";
      authError.textContent = "Google-fiók ellenőrzése...";
      try {
        const res = await fetch("/api/auth/google-token", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ access_token: accessToken })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Sikertelen belépés");
        authError.textContent = "";
        setUser(data.user);
      } catch (err) {
        authError.style.color = "#fca5a5";
        authError.textContent = err.message;
      } finally {
        isSigningIn = false;
        googleLoginBtn.disabled = false;
        googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
      }
    }

    function ensureTokenClient() {
      if (tokenClient) return true;
      if (!googleClientId || !window.google?.accounts?.oauth2) return false;
      tokenClient = window.google.accounts.oauth2.initTokenClient({
        client_id: googleClientId,
        scope: "openid profile email",
        prompt: "select_account",
        error_callback: (err) => {
          isSigningIn = false;
          googleLoginBtn.disabled = false;
          googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
          authError.style.color = "#fca5a5";
          authError.textContent = "A Google felugró ablak nem nyílt meg vagy megszakadt (" + (err?.type || "popup") + ").";
        },
        callback: (resp) => {
          if (resp.error) {
            isSigningIn = false;
            googleLoginBtn.disabled = false;
            googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
            authError.style.color = "#fca5a5";
            authError.textContent = "Belépés megszakítva: " + resp.error;
            return;
          }
          handleAccessToken(resp.access_token);
        }
      });
      return true;
    }

    function loadGoogleScriptFallback() {
      return new Promise((resolve) => {
        if (window.google?.accounts?.oauth2) return resolve(true);
        const existing = document.querySelector('script[src*="accounts.google.com/gsi/client"]');
        if (existing) {
          existing.addEventListener("load", () => resolve(Boolean(window.google?.accounts?.oauth2)), { once: true });
          existing.addEventListener("error", () => resolve(false), { once: true });
          return;
        }
        const script = document.createElement("script");
        script.src = "https://accounts.google.com/gsi/client";
        script.async = true;
        script.defer = true;
        script.onload = () => resolve(Boolean(window.google?.accounts?.oauth2));
        script.onerror = () => resolve(false);
        document.head.appendChild(script);
      });
    }

    googleLoginBtn.addEventListener("click", async () => {
      if (isSigningIn) return;
      isSigningIn = true;
      googleLoginBtn.disabled = true;
      googleLoginBtn.textContent = "Fiókválasztó megnyitása...";
      authError.style.color = "#93c5fd";
      authError.textContent = "Kapcsolódás a Google-bejelentkezéshez...";

      if (!googleClientId) {
        try {
          const res = await fetch("/api/config");
          const cfg = await res.json();
          googleClientId = (cfg.google_client_id || "").trim();
        } catch (_) {}
      }

      if (!googleClientId) {
        isSigningIn = false;
        googleLoginBtn.disabled = false;
        googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
        authError.style.color = "#fca5a5";
        authError.textContent = "Hiányzik a GOOGLE_CLIENT_ID a szerveren (Render Environment).";
        return;
      }

      if (!ensureTokenClient()) {
        await loadGoogleScriptFallback();
      }

      if (ensureTokenClient()) {
        try {
          tokenClient.requestAccessToken({ prompt: "select_account" });
          setTimeout(() => {
            if (isSigningIn) {
              isSigningIn = false;
              googleLoginBtn.disabled = false;
              googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
            }
          }, 8000);
        } catch (err) {
          isSigningIn = false;
          googleLoginBtn.disabled = false;
          googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
          authError.style.color = "#fca5a5";
          authError.textContent = "Nem sikerült elindítani a Google-belépést: " + err.message;
        }
      } else {
        isSigningIn = false;
        googleLoginBtn.disabled = false;
        googleLoginBtn.textContent = "Bejelentkezés Google-fiókkal";
        authError.style.color = "#fca5a5";
        authError.textContent = "A Google-szkript nem érhető el (ellenőrizd a böngésző blokkolót vagy a Google Cloud Origins beállítást).";
      }
    });

    (async () => {
      const savedUser = localStorage.getItem("cosmic_user");
      if (savedUser) {
        try { setUser(JSON.parse(savedUser)); } catch (_) {}
      }
      try {
        const res = await fetch("/api/config");
        const cfg = await res.json();
        googleClientId = (cfg.google_client_id || "").trim();
        if (!googleClientId) {
          authError.textContent = "Hiányzik a GOOGLE_CLIENT_ID a szerveren.";
          return;
        }
        let attempts = 0;
        const waitGoogle = setInterval(() => {
          attempts += 1;
          if (ensureTokenClient()) {
            clearInterval(waitGoogle);
          } else if (attempts >= 40) {
            clearInterval(waitGoogle);
            authError.textContent = "A Google-szkript nem töltött be (ellenőrizd a blokkolókat/hálózatot).";
          }
        }, 250);
      } catch (_) {
        authError.textContent = "Nem sikerült betölteni a bejelentkezési beállítást.";
      }
    })();

    function isMobile() { return window.innerWidth <= 768; }
    function toggleMenu(open) {
      if (isMobile()) {
        sidebar.classList.toggle("open", open);
        overlay.classList.toggle("open", open);
      }
    }

    menuBtn.addEventListener("click", () => toggleMenu(!sidebar.classList.contains("open")));
    sidebarToggle.addEventListener("click", () => toggleMenu(false));
    overlay.addEventListener("click", () => toggleMenu(false));

    function resetChat() {
      if (!currentUser) {
        authGate.classList.remove("hidden");
        return;
      }
      createNewSession(true);
      if (isMobile()) toggleMenu(false);
    }

    newChat.addEventListener("click", resetChat);
    newChatMobile.addEventListener("click", resetChat);

    logoutBtn.addEventListener("click", () => {
      setUser(null);
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!currentUser) {
        authGate.classList.remove("hidden");
        return;
      }
      const text = input.value.trim();
      if (!text) return;

      const s = activeSession() || createNewSession(true);
      if (s.messages.length === 0) {
        s.title = text.slice(0, 32);
      }

      input.value = "";
      sendBtn.disabled = true;
      appendBubble("user", text);
      const aiBubble = appendBubble("ai", "Gondolkodom...");

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text, history: s.messages })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Szerverhiba");
        aiBubble.textContent = data.reply;
        s.messages.push({ role: "user", text }, { role: "ai", text: data.reply });
        saveSessions();
        renderHistoryList();
      } catch (err) {
        aiBubble.textContent = "Hiba: " + err.message;
      } finally {
        sendBtn.disabled = false;
        chat.scrollTop = chat.scrollHeight;
      }
    });
  </script>
</body>
</html>
