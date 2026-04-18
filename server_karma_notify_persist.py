#!/usr/bin/env python3
import json
import time
import urllib.parse
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8080

HTML = r"""
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Reddit Karma Strategy + Notifications</title>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700&family=Syne:wght@400;700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --bg:#0a0a0f; --surface:#111118; --surface2:#1a1a24; --border:#2a2a3a;
    --accent:#ff4500; --accent2:#ff6534; --text:#e8e8f0; --muted:#666680;
    --green:#00d68f; --blue:#4da6ff; --yellow:#f59e0b; --red:#ff5d5d;
  }
  *{margin:0;padding:0;box-sizing:border-box}
  body{background:var(--bg);color:var(--text);font-family:'JetBrains Mono',monospace;min-height:100vh;overflow-x:hidden}
  body::before{content:'';position:fixed;inset:0;background-image:linear-gradient(var(--border) 1px,transparent 1px),linear-gradient(90deg,var(--border) 1px,transparent 1px);background-size:40px 40px;opacity:.25;pointer-events:none;z-index:0}
  .app{position:relative;z-index:1;max-width:1600px;margin:0 auto;padding:20px 16px}
  header{display:flex;align-items:center;justify-content:space-between;margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid var(--border);flex-wrap:wrap;gap:10px}
  .logo{display:flex;align-items:center;gap:12px}.logo-icon{width:36px;height:36px;background:var(--accent);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:18px;animation:pulse-glow 2s ease-in-out infinite}
  @keyframes pulse-glow{0%,100%{box-shadow:0 0 20px rgba(255,69,0,.4)}50%{box-shadow:0 0 35px rgba(255,69,0,.7)}} .logo h1{font-family:'Syne',sans-serif;font-weight:800;font-size:20px}.logo span{color:var(--accent)}
  .top-right{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
  .live-badge{display:flex;align-items:center;gap:7px;background:rgba(0,214,143,.1);border:1px solid rgba(0,214,143,.3);border-radius:20px;padding:5px 12px;font-size:11px;color:var(--green);font-weight:500;letter-spacing:1px}
  .live-dot{width:7px;height:7px;border-radius:50%;background:var(--green);animation:blink 1.2s ease-in-out infinite}
  @keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
  .note-bar{background:rgba(0,214,143,.08);border:1px solid rgba(0,214,143,.2);color:#8bf0c9;border-radius:12px;padding:12px 14px;margin-bottom:16px;font-size:11px;line-height:1.5}
  .panel{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:16px;margin-bottom:16px}
  .row{display:flex;gap:12px;flex-wrap:wrap}
  .col-grow{flex:1;min-width:280px}
  .input-group{flex:1;min-width:180px;display:flex;flex-direction:column;gap:6px}
  .input-group label{font-size:10px;color:var(--muted);letter-spacing:1px;text-transform:uppercase}
  .input-group input,.input-group select,.input-group textarea{background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:10px 12px;color:var(--text);font-family:'JetBrains Mono',monospace;font-size:13px;outline:none;transition:border-color .2s;width:100%}
  .input-group input:focus,.input-group select:focus,.input-group textarea:focus{border-color:var(--accent)}
  .input-group textarea{min-height:96px;resize:vertical}
  .input-group input::placeholder,.input-group textarea::placeholder{color:var(--muted)}
  .btn{background:var(--accent);color:#fff;border:none;border-radius:8px;padding:10px 18px;font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;cursor:pointer;letter-spacing:.5px;transition:all .2s;white-space:nowrap;display:flex;align-items:center;gap:6px}
  .btn:hover{background:var(--accent2);transform:translateY(-1px);box-shadow:0 4px 15px rgba(255,69,0,.3)}
  .btn[disabled]{opacity:.55;cursor:not-allowed;transform:none;box-shadow:none}
  .btn-ghost{background:transparent;color:var(--muted);border:1px solid var(--border)}
  .btn-ghost:hover{color:var(--accent);border-color:var(--accent);background:rgba(255,69,0,.05);box-shadow:none}
  .btn-blue{background:#2563eb}.btn-blue:hover{background:#3b82f6;box-shadow:0 4px 15px rgba(59,130,246,.3)}
  .btn-green{background:#0a8f62}.btn-green:hover{background:#0fb278;box-shadow:0 4px 15px rgba(15,178,120,.25)}
  .btn-yellow{background:#9a6a00}.btn-yellow:hover{background:#bb8300;box-shadow:0 4px 15px rgba(187,131,0,.25)}
  .stats-bar{display:flex;gap:16px;margin-bottom:20px;padding:12px 18px;background:var(--surface);border:1px solid var(--border);border-radius:10px;flex-wrap:wrap}
  .stat{display:flex;flex-direction:column;gap:2px}.stat-value{font-family:'Syne',sans-serif;font-size:20px;font-weight:800;color:var(--accent)}.stat-label{font-size:9px;color:var(--muted);letter-spacing:1px;text-transform:uppercase}.stat-divider{width:1px;background:var(--border);align-self:stretch}
  .accounts-bar{display:flex;gap:8px;margin-bottom:20px;flex-wrap:wrap;align-items:center}
  .account-tab{display:flex;align-items:center;gap:8px;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:7px 12px;cursor:pointer;transition:all .2s;font-size:12px}
  .account-tab:hover{border-color:var(--accent)}.account-tab.active{border-color:var(--accent);background:rgba(255,69,0,.08);color:var(--accent)}.tab-all{background:rgba(255,69,0,.1);border-color:rgba(255,69,0,.3)}
  .tab-avatar{width:20px;height:20px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:white;flex-shrink:0}
  .tab-count{background:var(--accent);color:#fff;border-radius:10px;padding:1px 6px;font-size:10px;font-weight:700}.tab-remove{color:var(--muted);cursor:pointer;font-size:16px;line-height:1;transition:color .2s}.tab-remove:hover{color:var(--accent)}
  .layout-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:16px;align-items:start}
  @media (max-width:1150px){.layout-grid{grid-template-columns:1fr}}
  .analysis-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  @media (max-width:900px){.analysis-grid{grid-template-columns:1fr}}
  .section-title,.column-title{font-family:'Syne',sans-serif;font-size:12px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:var(--muted);display:flex;align-items:center;gap:7px;margin-bottom:12px}
  .column-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}.column-count{font-size:11px;color:var(--muted)}
  .box{background:rgba(255,255,255,.02);border:1px solid var(--border);border-radius:12px;padding:14px}
  .summary-box{min-height:120px;max-height:200px;overflow:auto;white-space:pre-wrap;line-height:1.6;font-size:13px}
  .plan-box{min-height:220px;max-height:420px;overflow:auto;white-space:normal;line-height:1.65;font-size:13px}
  .hint{font-size:11px;color:var(--muted);line-height:1.5}.key-status{font-size:11px}.ok{color:var(--green)}.bad{color:var(--red)}.warn{color:var(--yellow)}
  .step{padding:12px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,.02);margin-bottom:10px}.step:last-child{margin-bottom:0}
  .step-head{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;margin-bottom:8px}.step-title{font-weight:700;color:var(--text)}
  .badge{font-size:10px;padding:3px 7px;border-radius:999px;background:rgba(77,166,255,.12);border:1px solid rgba(77,166,255,.25);color:var(--blue)}
  .badge-hot{background:rgba(0,214,143,.12);border-color:rgba(0,214,143,.3);color:var(--green)}
  .badge-warm{background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.3);color:var(--yellow)}
  .badge-cold{background:rgba(255,93,93,.12);border-color:rgba(255,93,93,.3);color:var(--red)}
  .step p{font-size:12px;line-height:1.55;color:var(--muted);margin-bottom:6px}.step p:last-child{margin-bottom:0}
  .checklist-box,.notif-box{max-height:520px;overflow:auto}
  .check-item{display:flex;gap:10px;align-items:flex-start;padding:10px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,.02);margin-bottom:8px}.check-item:last-child{margin-bottom:0}
  .check-item input{margin-top:2px;transform:scale(1.15)}.check-item.done{border-color:rgba(0,214,143,.35);background:rgba(0,214,143,.05)}.check-text{font-size:13px;line-height:1.5}
  .mini-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media (max-width:720px){.mini-grid{grid-template-columns:1fr}}
  .chips{display:flex;flex-wrap:wrap;gap:8px}.chip{font-size:11px;padding:6px 10px;border-radius:999px;background:rgba(255,69,0,.09);border:1px solid rgba(255,69,0,.22);color:var(--text)}
  .content-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media (max-width:1000px){.content-grid{grid-template-columns:1fr}}
  .feed{display:flex;flex-direction:column;gap:8px;max-height:65vh;overflow-y:auto;padding-right:3px}
  .feed-item,.notif-item{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:12px 14px;transition:all .2s;position:relative;overflow:hidden}
  .feed-item{cursor:pointer;animation:slideIn .3s ease}
  @keyframes slideIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:translateY(0)}}
  .feed-item::before,.notif-item::before{content:'';position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent);opacity:0;transition:opacity .2s}
  .feed-item:hover{border-color:rgba(255,69,0,.4);transform:translateX(3px)}.feed-item:hover::before,.notif-item:hover::before{opacity:1}
  @keyframes newPulse{0%{background:rgba(0,214,143,.12)}100%{background:var(--surface)}} .feed-item.is-new,.notif-item.is-new{animation:newPulse .8s ease}
  .item-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:7px;gap:8px}.item-account{display:flex;align-items:center;gap:6px;font-size:11px;font-weight:600;min-width:0}.item-account-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}.item-time{font-size:10px;color:var(--muted);white-space:nowrap}
  .item-title{font-size:12px;color:var(--text);line-height:1.4;margin-bottom:6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.item-body{font-size:11px;color:var(--muted);line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:8px}.item-meta{display:flex;align-items:center;gap:12px;font-size:10px;color:var(--muted);flex-wrap:wrap}.item-sub{color:var(--blue)}.item-score{color:var(--accent)}
  .notif-head{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;margin-bottom:8px}
  .notif-title{font-weight:700;font-size:12px;line-height:1.45}
  .notif-snippet{font-size:12px;line-height:1.55;color:var(--muted);margin:8px 0}
  .notif-meta{display:flex;flex-wrap:wrap;gap:8px;font-size:10px;color:var(--muted);margin-bottom:10px}
  .notif-actions{display:flex;gap:8px;flex-wrap:wrap}
  .advice{margin-top:10px;padding:10px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,.02);white-space:pre-wrap;line-height:1.55;font-size:12px}
  .empty-state{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:50px 20px;color:var(--muted);gap:10px;text-align:center}.empty-icon{font-size:40px;opacity:.3}.empty-text{font-size:12px;line-height:1.6}
  .loading-item{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:8px}
  .skeleton{background:linear-gradient(90deg,var(--surface2) 25%,var(--border) 50%,var(--surface2) 75%);background-size:200% 100%;animation:shimmer 1.5s infinite;border-radius:4px}
  @keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}
  .sk-sm{height:10px;width:35%}.sk-md{height:13px;width:80%}.sk-lg{height:10px;width:60%}
  .error-item{background:rgba(255,69,0,.05);border:1px solid rgba(255,69,0,.2);border-radius:8px;padding:12px 14px;font-size:11px;color:#ff6534;line-height:1.5}
  .notification{position:fixed;top:20px;right:16px;background:var(--green);color:#000;padding:10px 16px;border-radius:8px;font-size:12px;font-weight:700;z-index:100;transform:translateX(130%);transition:transform .3s ease}.notification.show{transform:translateX(0)}
  @keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}} .spin{display:inline-block;animation:spin 1s linear infinite}
  .timer-label{font-size:10px;color:var(--muted)}
</style>
</head>
<body>
<div class="app">
  <header>
    <div class="logo"><div class="logo-icon">👾</div><h1>Reddit<span>Karma</span> Strategy</h1></div>
    <div class="top-right"><span class="timer-label" id="timerDisplay"></span><div class="live-badge"><div class="live-dot"></div>LIVE</div></div>
  </header>

  <div class="note-bar">
    Добавлен выбор провайдера Claude/Gemini и окно новых комментариев под твоими постами. Советы по ответу выдаются как ручные заметки, а не автопостинг.
  </div>

  <div class="panel">
    <div class="row">
      <div class="input-group" style="max-width:180px">
        <label>LLM provider</label>
        <select id="providerSelect" onchange="onProviderChange()">
          <option value="anthropic" selected>Claude</option>
          <option value="gemini">Gemini</option>
        </select>
      </div>
      <div class="input-group col-grow">
        <label>API key</label>
        <input type="password" id="apiKeyInput" placeholder="API key for selected provider" />
      </div>
      <div class="input-group" style="max-width:240px">
        <label>Model</label>
        <select id="modelSelect"></select>
      </div>
      <div class="input-group" style="max-width:220px">
        <label>Focus</label>
        <select id="focusSelect">
          <option value="karma" selected>Набивка кармы</option>
          <option value="posts">Сильнее посты</option>
          <option value="comments">Сильнее комменты</option>
          <option value="repair">Исправить ошибки</option>
        </select>
      </div>
    </div>
    <div class="row" style="margin-top:12px;align-items:flex-end">
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button class="btn btn-blue" onclick="saveApiKey()">💾 Сохранить ключ</button>
        <button class="btn btn-ghost" onclick="clearApiKey()">🗑 Очистить ключ</button>
        <span class="key-status" id="keyStatus">Ключ не сохранён</span>
      </div>
    </div>
    <div class="hint" style="margin-top:10px">
      Для Claude используются Messages API и актуальные Claude 4.6/4.7 модели. Для Gemini используются Gemini API REST generateContent и модели Gemini 2.5 Flash / Flash-Lite. citeturn268354search5turn268354search2turn268354search4turn268354search0
    </div>
  </div>

  <div class="panel">
    <div class="row" style="align-items:flex-end">
      <div class="input-group">
        <label>Reddit username</label>
        <input type="text" id="usernameInput" placeholder="u/example_user" />
      </div>
      <div class="input-group" style="max-width:180px">
        <label>Интервал</label>
        <select id="refreshSelect">
          <option value="60">60 сек</option>
          <option value="90" selected>90 сек</option>
          <option value="120">120 сек</option>
          <option value="180">180 сек</option>
        </select>
      </div>
      <button class="btn" onclick="addAccount()">+ Добавить</button>
      <button class="btn btn-ghost" id="refreshBtn" onclick="refreshAll()"><span id="refreshIcon">↻</span> Обновить</button>
      <button class="btn btn-blue" id="analyzeBtn" onclick="analyzeSelected(false)">🧠 Построить план</button>
      <button class="btn btn-green" id="reanalyzeBtn" onclick="analyzeSelected(true)">🔁 Обновить стратегию</button>
    </div>
  </div>

  <div class="stats-bar" id="statsBar" style="display:none">
    <div class="stat"><div class="stat-value" id="statAccounts">0</div><div class="stat-label">Аккаунты</div></div>
    <div class="stat-divider"></div>
    <div class="stat"><div class="stat-value" id="statPosts">0</div><div class="stat-label">Постов</div></div>
    <div class="stat-divider"></div>
    <div class="stat"><div class="stat-value" id="statComments">0</div><div class="stat-label">Коммент.</div></div>
    <div class="stat-divider"></div>
    <div class="stat"><div class="stat-value" id="statNew">0</div><div class="stat-label">Новых</div></div>
  </div>

  <div class="accounts-bar" id="accountsBar" style="display:none"></div>

  <div class="layout-grid">
    <div>
      <div class="panel">
        <div class="column-header">
          <div class="column-title">🧠 Стратегия</div>
          <div class="column-count" id="analysisTarget">Выбери аккаунт</div>
        </div>

        <div class="analysis-grid">
          <div class="box summary-box" id="summaryBox">Тут появится короткий сжатый вывод по аккаунту.</div>
          <div class="box summary-box" id="priorityBox">Тут появится главный фокус и ближайшая цель.</div>
        </div>

        <div class="section-title" style="margin-top:16px">📌 Пошаговый план</div>
        <div class="box plan-box" id="planBox">Выбери аккаунт и нажми “Построить план”.</div>

        <div class="section-title" style="margin-top:16px">💡 Идеи и правила</div>
        <div class="mini-grid">
          <div class="box">
            <div class="hint" style="margin-bottom:10px">Идеи для следующих постов</div>
            <div class="chips" id="ideasBox"></div>
          </div>
          <div class="box">
            <div class="hint" style="margin-bottom:10px">Правила для комментариев</div>
            <div class="chips" id="rulesBox"></div>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="column-header">
          <div class="column-title">🔔 Новые комментарии под постами</div>
          <div class="column-count" id="notifCount">0</div>
        </div>
        <div class="row" style="margin-bottom:12px">
          <button class="btn btn-ghost" onclick="refreshReplies()">↻ Обновить комментарии</button>
          <button class="btn btn-yellow" onclick="markRepliesSeen()">✓ Отметить просмотренными</button>
        </div>
        <div class="box notif-box" id="notifBox">
          <div class="hint">Здесь будут новые комментарии под постами выбранного аккаунта и подсказки, когда стоит отвечать.</div>
        </div>
      </div>
    </div>

    <div>
      <div class="panel">
        <div class="column-header">
          <div class="column-title">✅ Чек-лист выполнения</div>
          <div class="column-count">Сохраняется автоматически</div>
        </div>
        <div class="box checklist-box" id="checklistBox">
          <div class="hint">После анализа здесь появятся шаги с галочками.</div>
        </div>

        <div class="section-title" style="margin-top:16px">📝 Реакция и прогресс</div>
        <div class="input-group">
          <label>Что произошло после выполнения шагов</label>
          <textarea id="progressNotes" placeholder="Например: написал 12 комментариев, 3 ушли в плюс, 1 удалили, 2 поста не набрали, лучший комментарий получил 18 апвотов..."></textarea>
        </div>

        <div class="mini-grid" style="margin-top:12px">
          <div class="input-group">
            <label>Изменение кармы</label>
            <input type="text" id="karmaDeltaInput" placeholder="+23 / -4 / 0" />
          </div>
          <div class="input-group">
            <label>Главная проблема</label>
            <input type="text" id="problemInput" placeholder="Например: посты тонут, комменты игнорят" />
          </div>
        </div>

        <div class="row" style="margin-top:12px">
          <button class="btn btn-ghost" onclick="saveProgressNotes()">💾 Сохранить заметки</button>
          <button class="btn btn-green" onclick="analyzeSelected(true)">🔁 Перестроить стратегию</button>
        </div>
      </div>
    </div>
  </div>

  <div class="content-grid" style="margin-top:16px">
    <div>
      <div class="column-header"><div class="column-title">📝 Посты</div><div class="column-count" id="postsCount">0</div></div>
      <div class="feed" id="postsFeed"><div class="empty-state"><div class="empty-icon">📭</div><div class="empty-text">Добавь Reddit аккаунт,<br>чтобы видеть посты</div></div></div>
    </div>
    <div>
      <div class="column-header"><div class="column-title">💬 Комментарии</div><div class="column-count" id="commentsCount">0</div></div>
      <div class="feed" id="commentsFeed"><div class="empty-state"><div class="empty-icon">🗨️</div><div class="empty-text">Комментарии появятся<br>здесь автоматически</div></div></div>
    </div>
  </div>
</div>

<div class="notification" id="notification"></div>

<script>
const COLORS = ['#ff4500','#4da6ff','#00d68f','#f59e0b','#a78bfa','#f43f5e','#06b6d4','#84cc16'];
const ACCOUNTS_KEY = 'reddit_saved_accounts_v3';
const PROVIDER_KEYS = 'provider_api_keys_v3';
const STRATEGY_KEY = 'reddit_strategy_state_v3';
const SEEN_REPLIES_KEY = 'reddit_seen_replies_v1';
const MODEL_OPTIONS = {
  anthropic: [
    {value:'claude-sonnet-4-6', label:'Claude Sonnet 4.6'},
    {value:'claude-opus-4-7', label:'Claude Opus 4.7'}
  ],
  gemini: [
    {value:'gemini-2.5-flash', label:'Gemini 2.5 Flash'},
    {value:'gemini-2.5-flash-lite', label:'Gemini 2.5 Flash-Lite'}
  ]
};

let REFRESH_SEC = 90;
let accounts = [];
let selectedTab = 'all';
let allPosts = {};
let allComments = {};
let allReplies = {};
let knownIds = new Set();
let newCount = 0;
let countdown = REFRESH_SEC;
let timerInterval = null;
let isRefreshing = false;
let isAnalyzing = false;
let strategyState = {};
let seenReplies = {};
let activeAdviceId = null;

let persistedState = { providerKeys: {}, accounts: [], strategyState: {}, seenReplies: {} };

async function apiGetState(){
  const res = await fetch('/api/state');
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data.state || {};
}
async function apiSaveState(){
  const payload = {
    providerKeys: persistedState.providerKeys || {},
    accounts: accounts.map(a => a.name),
    strategyState: strategyState || {},
    seenReplies: seenReplies || {}
  };
  const res = await fetch('/api/state', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}
async function persistStateSilently(){
  try{ await apiSaveState(); }catch(e){ console.error('persist failed', e); }
}

function getColor(i){ return COLORS[i % COLORS.length]; }
function normalizeUser(input){ return String(input || '').trim().replace(/^\/?u\//i, '').trim(); }
function showNotification(msg){
  const el = document.getElementById('notification');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 2500);
}
function esc(s){ return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); }
function escAttr(s){ return esc(s).replace(/`/g, '&#96;'); }
function timeAgo(utc){
  if (!utc) return '—';
  const diff = Math.floor(Date.now()/1000) - utc;
  if (diff < 60) return `${diff}с`;
  if (diff < 3600) return `${Math.floor(diff/60)}м`;
  if (diff < 86400) return `${Math.floor(diff/3600)}ч`;
  return `${Math.floor(diff/86400)}д`;
}
function loadSeenReplies(){ seenReplies = persistedState.seenReplies || {}; }
function saveSeenReplies(){ persistedState.seenReplies = seenReplies || {}; persistStateSilently(); }
function getProvider(){ return document.getElementById('providerSelect').value; }

function onProviderChange(){
  const provider = getProvider();
  const modelSelect = document.getElementById('modelSelect');
  modelSelect.innerHTML = '';
  (MODEL_OPTIONS[provider] || []).forEach((m, idx) => {
    const opt = document.createElement('option');
    opt.value = m.value;
    opt.textContent = m.label;
    if (idx === 0) opt.selected = true;
    modelSelect.appendChild(opt);
  });
  const keys = persistedState.providerKeys || {};
  document.getElementById('apiKeyInput').value = keys[provider] || '';
  updateKeyStatus();
}
function saveApiKey(){
  const provider = getProvider();
  const key = document.getElementById('apiKeyInput').value.trim();
  if (!key) return showNotification('Введи API key');
  persistedState.providerKeys = persistedState.providerKeys || {};
  persistedState.providerKeys[provider] = key;
  persistStateSilently();
  updateKeyStatus();
  showNotification('Ключ сохранён');
}
function clearApiKey(){
  const provider = getProvider();
  persistedState.providerKeys = persistedState.providerKeys || {};
  delete persistedState.providerKeys[provider];
  persistStateSilently();
  document.getElementById('apiKeyInput').value = '';
  updateKeyStatus();
  showNotification('Ключ удалён');
}
function getSavedKey(){
  const keys = persistedState.providerKeys || {};
  return keys[getProvider()] || document.getElementById('apiKeyInput').value.trim() || '';
}
function updateKeyStatus(){
  const key = getSavedKey();
  const el = document.getElementById('keyStatus');
  if (key){ el.textContent = 'Ключ сохранён'; el.className = 'key-status ok'; }
  else { el.textContent = 'Ключ не сохранён'; el.className = 'key-status bad'; }
}
function saveAccounts(){ persistedState.accounts = accounts.map(a => a.name); persistStateSilently(); }

function loadAccounts(){
  try{
    const saved = Array.isArray(persistedState.accounts) ? persistedState.accounts : [];
    if (!Array.isArray(saved)) return;
    saved.forEach(name => {
      const val = normalizeUser(name);
      if (!val || accounts.find(a => a.name.toLowerCase() === val.toLowerCase())) return;
      const account = { name: val, color: getColor(accounts.length), loading: false, error: null };
      accounts.push(account);
      allPosts[val] = [];
      allComments[val] = [];
      allReplies[val] = [];
    });
    if (accounts.length){
      document.getElementById('statsBar').style.display = 'flex';
      document.getElementById('accountsBar').style.display = 'flex';
      renderTabs();
      accounts.forEach(acc => fetchAccount(acc, true));
      startAutoRefresh();
    }
  }catch{}
}
function showSkeletons(){
  const sk = () => Array(3).fill(0).map(() => `
    <div class="loading-item">
      <div class="skeleton sk-sm"></div>
      <div class="skeleton sk-md"></div>
      <div class="skeleton sk-lg"></div>
      <div class="skeleton sk-sm"></div>
    </div>`).join('');
  const pf = document.getElementById('postsFeed');
  const cf = document.getElementById('commentsFeed');
  if (!pf.querySelector('.feed-item')) pf.innerHTML = sk();
  if (!cf.querySelector('.feed-item')) cf.innerHTML = sk();
}

function loadStrategyState(){ strategyState = persistedState.strategyState || {}; }
function saveStrategyState(){ persistedState.strategyState = strategyState || {}; persistStateSilently(); }
function ensureUserState(username){
  if (!strategyState[username]){
    strategyState[username] = { checklist: [], progress_notes: '', karma_delta: '', problem: '', analysis: null, reply_advice: {} };
  }
  return strategyState[username];
}
function saveProgressNotes(){
  if (selectedTab === 'all') return showNotification('Выбери конкретный аккаунт');
  const st = ensureUserState(selectedTab);
  st.progress_notes = document.getElementById('progressNotes').value.trim();
  st.karma_delta = document.getElementById('karmaDeltaInput').value.trim();
  st.problem = document.getElementById('problemInput').value.trim();
  saveStrategyState();
  showNotification('Заметки сохранены');
}
function loadProgressNotesForSelected(){
  const notes = document.getElementById('progressNotes');
  const delta = document.getElementById('karmaDeltaInput');
  const problem = document.getElementById('problemInput');
  if (selectedTab === 'all'){ notes.value=''; delta.value=''; problem.value=''; return; }
  const st = ensureUserState(selectedTab);
  notes.value = st.progress_notes || '';
  delta.value = st.karma_delta || '';
  problem.value = st.problem || '';
}

async function apiFetch(username, type){
  const res = await fetch(`/api/user?username=${encodeURIComponent(username)}&type=${encodeURIComponent(type)}`);
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data.items || [];
}
async function apiFetchReplies(username){
  const res = await fetch(`/api/replies?username=${encodeURIComponent(username)}`);
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data.items || [];
}
async function apiAnalyze(payload){
  const res = await fetch('/api/analyze', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) });
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data.analysis || {};
}
async function apiReplyAdvice(payload){
  const res = await fetch('/api/reply_advice', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) });
  const data = await res.json();
  if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data.advice || {};
}

function addAccount(){
  const val = normalizeUser(document.getElementById('usernameInput').value);
  if (!val) return;
  if (accounts.find(a => a.name.toLowerCase() === val.toLowerCase())) return showNotification('Уже добавлен');
  const account = { name: val, color: getColor(accounts.length), loading: false, error: null };
  accounts.push(account);
  allPosts[val] = []; allComments[val] = []; allReplies[val] = [];
  ensureUserState(val);
  saveStrategyState(); saveAccounts();
  document.getElementById('usernameInput').value = '';
  document.getElementById('statsBar').style.display = 'flex';
  document.getElementById('accountsBar').style.display = 'flex';
  renderTabs(); showSkeletons();
  fetchAccount(account, true); fetchReplies(val, true);
  startAutoRefresh();
}

function removeAccount(name){
  accounts = accounts.filter(a => a.name !== name);
  delete allPosts[name]; delete allComments[name]; delete allReplies[name];
  delete strategyState[name]; delete seenReplies[name];
  saveStrategyState(); saveSeenReplies(); saveAccounts();
  if (selectedTab === name) selectedTab = 'all';
  renderTabs(); renderFeed(); renderRepliesForSelected(); updateStats(); updateAnalysisTarget(); renderAnalysisForSelected(); loadProgressNotesForSelected();
  if (!accounts.length){ document.getElementById('statsBar').style.display = 'none'; document.getElementById('accountsBar').style.display = 'none'; }
}

async function fetchAccount(account, firstLoad){
  account.loading = true; account.error = null; renderTabs();
  try{
    const [posts, comments] = await Promise.all([ apiFetch(account.name, 'submitted'), apiFetch(account.name, 'comments') ]);
    let added = 0;
    allPosts[account.name] = posts.map(p => { const isNew = !firstLoad && !knownIds.has(p.id); if (isNew) added++; knownIds.add(String(p.id)); return { ...p, account: account.name, color: account.color, isNew }; });
    allComments[account.name] = comments.map(c => { const isNew = !firstLoad && !knownIds.has(c.id); if (isNew) added++; knownIds.add(String(c.id)); return { ...c, account: account.name, color: account.color, isNew }; });
    if (!firstLoad) newCount += added;
  }catch(e){ account.error = `Ошибка: ${e.message}`; }
  account.loading = false; renderTabs(); renderFeed(); updateStats();
}

async function fetchReplies(username, firstLoad){
  try{
    const items = await apiFetchReplies(username);
    const seenSet = new Set(seenReplies[username] || []);
    allReplies[username] = items.map(item => ({ ...item, isNew: !seenSet.has(item.id) && !firstLoad }));
    if (selectedTab === username || selectedTab === 'all') renderRepliesForSelected();
  }catch(e){
    console.error(e);
  }
}

function renderTabs(){
  const bar = document.getElementById('accountsBar');
  bar.innerHTML = `<div class="account-tab tab-all ${selectedTab==='all'?'active':''}" onclick="selectTab('all')">📊 Все</div>`;
  accounts.forEach(acc => {
    const total = (allPosts[acc.name] || []).length + (allComments[acc.name] || []).length;
    const div = document.createElement('div');
    div.className = `account-tab ${selectedTab===acc.name?'active':''}`;
    div.innerHTML = `<div class="tab-avatar" style="background:${acc.color}">${esc(acc.name[0].toUpperCase())}</div><span>u/${esc(acc.name)}</span>${total ? `<span class="tab-count">${total}</span>` : ''}${acc.loading ? `<span class="spin" style="font-size:11px">↻</span>` : ''}<span class="tab-remove" onclick="event.stopPropagation();removeAccount('${escAttr(acc.name)}')">×</span>`;
    div.onclick = () => selectTab(acc.name); bar.appendChild(div);
  });
}

function selectTab(name){
  selectedTab = name;
  renderTabs(); renderFeed(); updateAnalysisTarget(); renderAnalysisForSelected(); loadProgressNotesForSelected(); renderRepliesForSelected();
}

function renderItem(item){
  const url = item.permalink ? `https://reddit.com${item.permalink}` : '#';
  const title = item.title || item.body?.slice(0,80) || '(без заголовка)';
  const body = item.body || '';
  return `<div class="feed-item ${item.isNew?'is-new':''}" onclick="window.open('${escAttr(url)}','_blank')"><div class="item-header"><div class="item-account" style="color:${item.color}"><div class="item-account-dot" style="background:${item.color}"></div>u/${esc(item.account)}</div><div class="item-time">${timeAgo(item.created_utc)}</div></div><div class="item-title">${esc(title)}</div>${body ? `<div class="item-body">${esc(body.slice(0,220))}</div>` : ''}<div class="item-meta"><span class="item-sub">${esc(item.subreddit||'')}</span><span class="item-score">▲ ${item.score||0}</span></div></div>`;
}

function renderFeed(){
  const targets = selectedTab === 'all' ? accounts.map(a => a.name) : [selectedTab];
  let posts = [], comments = [];
  targets.forEach(n => { posts = posts.concat(allPosts[n] || []); comments = comments.concat(allComments[n] || []); });
  posts.sort((a,b) => (b.created_utc || 0) - (a.created_utc || 0)); comments.sort((a,b) => (b.created_utc || 0) - (a.created_utc || 0));
  document.getElementById('postsCount').textContent = posts.length; document.getElementById('commentsCount').textContent = comments.length;
  const pf = document.getElementById('postsFeed'); const cf = document.getElementById('commentsFeed');
  const anyLoading = targets.some(n => accounts.find(a => a.name===n)?.loading); const errAcc = selectedTab !== 'all' ? accounts.find(a => a.name===selectedTab && a.error) : null;
  if (posts.length === 0 && !anyLoading) pf.innerHTML = errAcc ? `<div class="error-item">⚠️ ${esc(errAcc.error)}</div>` : `<div class="empty-state"><div class="empty-icon">📭</div><div class="empty-text">Постов нет</div></div>`; else if (posts.length > 0) pf.innerHTML = posts.map(renderItem).join('');
  if (comments.length === 0 && !anyLoading) cf.innerHTML = errAcc ? `<div class="error-item">⚠️ ${esc(errAcc.error)}</div>` : `<div class="empty-state"><div class="empty-icon">🗨️</div><div class="empty-text">Комментариев нет</div></div>`; else if (comments.length > 0) cf.innerHTML = comments.map(renderItem).join('');
}

function updateStats(){
  let tp=0, tc=0; accounts.forEach(a => { tp += (allPosts[a.name] || []).length; tc += (allComments[a.name] || []).length; });
  document.getElementById('statAccounts').textContent = accounts.length; document.getElementById('statPosts').textContent = tp; document.getElementById('statComments').textContent = tc; document.getElementById('statNew').textContent = newCount;
}
function updateAnalysisTarget(){ document.getElementById('analysisTarget').textContent = selectedTab === 'all' ? 'Выбери конкретный аккаунт' : `u/${selectedTab}`; }
function setText(id, value, fallback='—'){ document.getElementById(id).textContent = value || fallback; }
function renderChips(targetId, items){ const el = document.getElementById(targetId); el.innerHTML = ''; (items || []).forEach(item => { const div = document.createElement('div'); div.className = 'chip'; div.textContent = item; el.appendChild(div); }); if (!el.innerHTML) el.innerHTML = '<div class="hint">Пока пусто</div>'; }
function renderPlan(steps){
  const box = document.getElementById('planBox');
  if (!steps || !steps.length){ box.innerHTML = '<div class="hint">Пока нет шагов.</div>'; return; }
  box.innerHTML = steps.map((step, idx) => `<div class="step"><div class="step-head"><div class="step-title">${idx+1}. ${esc(step.title || 'Шаг')}</div><div class="badge">${esc(step.priority || 'medium')}</div></div><p><strong>Что делать:</strong> ${esc(step.action || '')}</p><p><strong>Зачем:</strong> ${esc(step.why || '')}</p><p><strong>Сигнал успеха:</strong> ${esc(step.success_signal || '')}</p></div>`).join('');
}
function renderChecklist(username){
  const box = document.getElementById('checklistBox');
  if (selectedTab === 'all'){ box.innerHTML = '<div class="hint">Выбери аккаунт, чтобы видеть чек-лист.</div>'; return; }
  const st = ensureUserState(username); const items = st.checklist || [];
  if (!items.length){ box.innerHTML = '<div class="hint">После анализа здесь появятся действия с галочками.</div>'; return; }
  box.innerHTML = items.map((item, idx) => `<label class="check-item ${item.done ? 'done' : ''}"><input type="checkbox" ${item.done ? 'checked' : ''} onchange="toggleChecklistItem(${idx}, this.checked)" /><div class="check-text">${esc(item.text || '')}</div></label>`).join('');
}
function toggleChecklistItem(index, checked){
  if (selectedTab === 'all') return;
  const st = ensureUserState(selectedTab); if (!st.checklist[index]) return;
  st.checklist[index].done = checked; saveStrategyState(); renderChecklist(selectedTab);
}
function renderAnalysisForSelected(){
  if (selectedTab === 'all'){ setText('summaryBox','Тут появится короткий сжатый вывод по аккаунту.'); setText('priorityBox','Тут появится главный фокус и ближайшая цель.'); renderPlan([]); renderChips('ideasBox',[]); renderChips('rulesBox',[]); renderChecklist(''); return; }
  const st = ensureUserState(selectedTab); const analysis = st.analysis;
  if (!analysis){ setText('summaryBox','Для этого аккаунта ещё нет стратегии. Нажми “Построить план”.'); setText('priorityBox','После анализа тут появится ближайшая цель.'); renderPlan([]); renderChips('ideasBox',[]); renderChips('rulesBox',[]); renderChecklist(selectedTab); return; }
  setText('summaryBox', analysis.brief_summary || ''); setText('priorityBox', (analysis.priority || '') + '\n\n' + (analysis.primary_goal || '')); renderPlan(analysis.steps || []); renderChips('ideasBox', analysis.post_ideas || []); renderChips('rulesBox', analysis.comment_rules || []); renderChecklist(selectedTab);
}

function classifyUrgency(postAgeSec, commentAgeSec){
  if (postAgeSec <= 7200 && commentAgeSec <= 1800) return {label:'горячо', cls:'badge-hot', time:'лучше ответить сейчас'};
  if (postAgeSec <= 28800 && commentAgeSec <= 7200) return {label:'нормально', cls:'badge-warm', time:'ответить в ближайшие 30–90 минут'};
  return {label:'поздно', cls:'badge-cold', time:'если отвечать, то только если комментарий реально сильный'};
}
function renderRepliesForSelected(){
  const box = document.getElementById('notifBox');
  const countEl = document.getElementById('notifCount');
  let items = [];
  if (selectedTab === 'all') accounts.forEach(a => items = items.concat(allReplies[a.name] || []));
  else items = allReplies[selectedTab] || [];
  items.sort((a,b) => (b.created_utc || 0) - (a.created_utc || 0));
  countEl.textContent = items.length;
  if (!items.length){ box.innerHTML = '<div class="hint">Новых комментариев пока нет.</div>'; return; }

  const html = items.map(item => {
    const age = classifyUrgency(item.post_age_sec || 0, item.comment_age_sec || 0);
    const advice = selectedTab !== 'all' ? (ensureUserState(item.owner || selectedTab).reply_advice || {})[item.id] : null;
    return `<div class="notif-item ${item.isNew?'is-new':''}">
      <div class="notif-head">
        <div>
          <div class="notif-title">${esc(item.post_title || '(без заголовка)')}</div>
          <div class="notif-meta">
            <span>${esc(item.subreddit || '')}</span>
            <span>коммент от u/${esc(item.author || 'unknown')}</span>
            <span>пост: ${timeAgo(item.post_created_utc)}</span>
            <span>коммент: ${timeAgo(item.created_utc)}</span>
          </div>
        </div>
        <span class="badge ${age.cls}">${age.label}</span>
      </div>
      <div class="notif-snippet">${esc(item.body || '')}</div>
      <div class="notif-meta">
        <span>${esc(age.time)}</span>
        <span>▲ ${item.score || 0}</span>
      </div>
      <div class="notif-actions">
        <button class="btn btn-ghost" onclick="window.open('https://reddit.com${escAttr(item.comment_permalink || item.post_permalink || '')}','_blank')">Открыть</button>
        <button class="btn btn-blue" onclick="getReplyAdvice('${escAttr(item.id)}')">Подсказать ответ</button>
      </div>
      ${advice ? `<div class="advice">${esc(formatAdvice(advice))}</div>` : ''}
    </div>`;
  }).join('');
  box.innerHTML = html;
}
function formatAdvice(advice){
  return `Нужно ли отвечать: ${advice.should_reply || '—'}\nПриоритет: ${advice.priority || '—'}\nКогда: ${advice.best_time || '—'}\nПочему: ${advice.reason || '—'}\nУгол ответа: ${advice.angle || '—'}\n\nЧерновик 1:\n${advice.draft_reply || '—'}\n\nЧерновик 2:\n${advice.alt_reply || '—'}`;
}
async function refreshReplies(){
  if (selectedTab === 'all'){ await Promise.all(accounts.map(a => fetchReplies(a.name, false))); }
  else await fetchReplies(selectedTab, false);
  renderRepliesForSelected();
}
function markRepliesSeen(){
  const targets = selectedTab === 'all' ? accounts.map(a => a.name) : [selectedTab];
  targets.forEach(name => {
    seenReplies[name] = Array.from(new Set((allReplies[name] || []).map(x => x.id)));
    (allReplies[name] || []).forEach(x => x.isNew = false);
  });
  saveSeenReplies();
  renderRepliesForSelected();
  showNotification('Отмечено просмотренным');
}
function findReplyItem(id){
  for (const [owner, arr] of Object.entries(allReplies)){
    const item = (arr || []).find(x => x.id === id);
    if (item) return {owner, item};
  }
  return null;
}
async function getReplyAdvice(replyId){
  const apiKey = getSavedKey();
  if (!apiKey) return showNotification('Сначала введи API key');
  const found = findReplyItem(replyId);
  if (!found) return showNotification('Комментарий не найден');
  const {owner, item} = found;
  const provider = getProvider();
  const model = document.getElementById('modelSelect').value;
  activeAdviceId = replyId;
  try{
    const advice = await apiReplyAdvice({
      provider, api_key: apiKey, model, owner, comment: item
    });
    const st = ensureUserState(owner);
    st.reply_advice = st.reply_advice || {};
    st.reply_advice[item.id] = advice;
    saveStrategyState();
    renderRepliesForSelected();
    showNotification('Совет по ответу готов');
  }catch(e){
    showNotification('Ошибка совета: ' + e.message);
  }finally{
    activeAdviceId = null;
  }
}

async function refreshAll(){
  if (!accounts.length || isRefreshing) return;
  isRefreshing = true; newCount = 0; document.getElementById('refreshIcon').className = 'spin';
  try{
    await Promise.all(accounts.map(a => Promise.all([fetchAccount(a, false), fetchReplies(a.name, false)])));
    countdown = REFRESH_SEC;
    if (newCount > 0) showNotification(`+${newCount} новых!`);
  } finally {
    document.getElementById('refreshIcon').className = '';
    isRefreshing = false;
    renderRepliesForSelected();
  }
}
function startAutoRefresh(){
  if (timerInterval) return;
  timerInterval = setInterval(() => {
    countdown--;
    document.getElementById('timerDisplay').textContent = `↻ через ${countdown}с`;
    if (countdown <= 0){ countdown = REFRESH_SEC; refreshAll(); }
  }, 1000);
}

async function analyzeSelected(isFollowup){
  if (isAnalyzing) return;
  if (selectedTab === 'all') return showNotification('Выбери один аккаунт, а не Все');
  const apiKey = getSavedKey();
  if (!apiKey) return showNotification('Сначала введи API key');
  const username = selectedTab; const posts = allPosts[username] || []; const comments = allComments[username] || [];
  if (!posts.length && !comments.length) return showNotification('Сначала подтяни данные аккаунта');
  saveProgressNotes();
  const st = ensureUserState(username);
  const provider = getProvider();
  const model = document.getElementById('modelSelect').value;
  const focus = document.getElementById('focusSelect').value;
  const btnMain = document.getElementById('analyzeBtn'); const btnFollow = document.getElementById('reanalyzeBtn');
  isAnalyzing = true; btnMain.disabled = true; btnFollow.disabled = true;
  setText('summaryBox', 'Модель анализирует аккаунт...'); setText('priorityBox', 'Подожди несколько секунд...'); renderPlan([]);
  try{
    const analysis = await apiAnalyze({ provider, api_key: apiKey, model, focus, username, posts, comments, is_followup: !!isFollowup, progress: { checklist: st.checklist || [], progress_notes: st.progress_notes || '', karma_delta: st.karma_delta || '', problem: st.problem || '' } });
    st.analysis = analysis;
    const prev = st.checklist || [];
    st.checklist = (analysis.checklist || []).map(text => {
      const old = prev.find(x => x.text === text);
      return { text, done: old ? !!old.done : false };
    });
    saveStrategyState(); renderAnalysisForSelected(); showNotification(isFollowup ? 'Стратегия обновлена' : 'План построен');
  }catch(e){ setText('summaryBox', 'Ошибка аналитики: ' + e.message); setText('priorityBox', 'Проверь ключ, модель или лимиты.'); showNotification('Ошибка аналитики'); }
  finally{ btnMain.disabled = false; btnFollow.disabled = false; isAnalyzing = false; }
}

document.getElementById('usernameInput').addEventListener('keydown', e => { if (e.key === 'Enter') addAccount(); });
document.getElementById('refreshSelect').addEventListener('change', e => { REFRESH_SEC = Number(e.target.value) || 90; countdown = REFRESH_SEC; });
countdown = REFRESH_SEC; document.getElementById('timerDisplay').textContent = `↻ через ${countdown}с`;

async function initApp(){
  try{
    persistedState = await apiGetState();
  }catch(e){
    console.error('state load failed', e);
    persistedState = { providerKeys: {}, accounts: [], strategyState: {}, seenReplies: {} };
  }
  loadSeenReplies();
  loadStrategyState();
  onProviderChange();
  loadAccounts();
  updateAnalysisTarget();
  renderAnalysisForSelected();
  loadProgressNotesForSelected();
  renderRepliesForSelected();
}
initApp();
</script>
</body>
</html>
"""

CACHE_TTL = 20
CACHE = {}
STATE_FILE = "app_state.json"

def default_state():
    return {"providerKeys": {}, "accounts": [], "strategyState": {}, "seenReplies": {}}

def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                base = default_state()
                base.update(data)
                return base
    except FileNotFoundError:
        return default_state()
    except Exception:
        return default_state()
    return default_state()

def save_state(data):
    base = default_state()
    if isinstance(data, dict):
        base.update(data)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=2)
    return base


def now():
    return time.time()

def json_response(handler, status, obj):
    data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(data)

def text_response(handler, status, text, content_type="text/html; charset=utf-8"):
    data = text.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)

def read_json(handler):
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length) if length else b"{}"
    return json.loads(raw.decode("utf-8"))

def normalize_user(name: str) -> str:
    return name.strip().replace("/u/", "").replace("u/", "").strip()

def excerpt(text: str, limit: int = 220) -> str:
    text = (text or "").replace("\n", " ").replace("\r", " ").strip()
    text = " ".join(text.split())
    return text[:limit - 1].rstrip() + "…" if len(text) > limit else text

def fetch_json_url(url: str):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 RedditKarmaStrategy/3.0",
            "Accept": "application/json,text/plain,*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    return json.loads(raw)

def fetch_reddit_listing(username: str, listing_type: str):
    username = normalize_user(username)
    if not username:
        raise ValueError("Пустой username")
    if listing_type not in ("submitted", "comments"):
        raise ValueError("Неверный type")

    cache_key = ("listing", username.lower(), listing_type)
    entry = CACHE.get(cache_key)
    if entry and now() - entry["ts"] < CACHE_TTL:
        return entry["items"]

    url = f"https://www.reddit.com/user/{urllib.parse.quote(username)}/{listing_type}.json?limit=25&raw_json=1"
    payload = fetch_json_url(url)
    children = payload.get("data", {}).get("children", [])
    items = []
    for child in children:
        data = child.get("data", {})
        is_comment = listing_type == "comments"
        title = data.get("title") or data.get("link_title") or (excerpt(data.get("body", ""), 80) if is_comment else "(без заголовка)")
        body = data.get("body") if is_comment else data.get("selftext")
        items.append({
            "id": data.get("name") or data.get("id") or "",
            "title": title or "(без заголовка)",
            "body": excerpt(body or "", 220),
            "subreddit": data.get("subreddit_name_prefixed") or "",
            "score": int(data.get("score") or 0),
            "created_utc": int(data.get("created_utc") or 0),
            "permalink": data.get("permalink") or "",
        })
    CACHE[cache_key] = {"ts": now(), "items": items}
    return items

def flatten_comments(children, owner_username, post_meta, out):
    for child in children:
        if child.get("kind") != "t1":
            continue
        data = child.get("data", {}) or {}
        author = (data.get("author") or "").strip()
        if author and author.lower() != owner_username.lower():
            created_utc = int(data.get("created_utc") or 0)
            post_created = int(post_meta.get("post_created_utc") or 0)
            out.append({
                "id": data.get("name") or data.get("id") or "",
                "author": author or "unknown",
                "body": excerpt(data.get("body") or "", 300),
                "score": int(data.get("score") or 0),
                "created_utc": created_utc,
                "comment_permalink": data.get("permalink") or "",
                "post_title": post_meta.get("post_title") or "",
                "post_permalink": post_meta.get("post_permalink") or "",
                "post_created_utc": post_created,
                "post_age_sec": max(int(now()) - post_created, 0) if post_created else 0,
                "comment_age_sec": max(int(now()) - created_utc, 0) if created_utc else 0,
                "subreddit": post_meta.get("subreddit") or data.get("subreddit_name_prefixed") or "",
                "owner": owner_username,
            })
        replies = data.get("replies")
        if isinstance(replies, dict):
            flatten_comments(replies.get("data", {}).get("children", []), owner_username, post_meta, out)

def fetch_post_replies(username: str):
    username = normalize_user(username)
    if not username:
        raise ValueError("Пустой username")
    cache_key = ("replies", username.lower())
    entry = CACHE.get(cache_key)
    if entry and now() - entry["ts"] < CACHE_TTL:
        return entry["items"]

    posts = fetch_reddit_listing(username, "submitted")
    replies = []
    for post in posts[:6]:
        permalink = post.get("permalink") or ""
        if not permalink:
            continue
        url = f"https://www.reddit.com{permalink}.json?limit=30&sort=new&raw_json=1"
        try:
            payload = fetch_json_url(url)
            if not isinstance(payload, list) or len(payload) < 2:
                continue
            comments_children = payload[1].get("data", {}).get("children", [])
            meta = {
                "post_title": post.get("title") or "",
                "post_permalink": permalink,
                "post_created_utc": post.get("created_utc") or 0,
                "subreddit": post.get("subreddit") or "",
            }
            flatten_comments(comments_children, username, meta, replies)
        except Exception:
            continue

    replies.sort(key=lambda x: x.get("created_utc") or 0, reverse=True)
    replies = replies[:40]
    CACHE[cache_key] = {"ts": now(), "items": replies}
    return replies

def build_strategy_prompt(username, posts, comments, focus, is_followup, progress):
    focus_map = {
        "karma": "максимально быстро и безопасно набивать карму",
        "posts": "делать более сильные посты",
        "comments": "делать более сильные комментарии",
        "repair": "исправить ошибки, которые мешают росту",
    }
    focus_text = focus_map.get(focus, "набирать карму")
    data = {
        "username": username,
        "focus": focus_text,
        "is_followup": is_followup,
        "posts_count": len(posts),
        "comments_count": len(comments),
        "posts": posts[:25],
        "comments": comments[:25],
        "progress": progress or {},
    }
    return f"""
Ты аналитик Reddit-аккаунтов. Дай очень короткую, прикладную стратегию для аккаунта u/{username} под цель: {focus_text}.

Верни ТОЛЬКО JSON.
Формат:
{{
  "brief_summary": "3-5 коротких предложений",
  "priority": "1 главный фокус на ближайшие 3-5 дней",
  "primary_goal": "1 измеримая цель",
  "steps": [
    {{"title":"...", "priority":"high|medium|low", "action":"...", "why":"...", "success_signal":"..."}}
  ],
  "checklist": ["..."],
  "post_ideas": ["...","...","...","...","..."],
  "comment_rules": ["...","...","...","...","..."]
}}

Ограничения:
- без воды
- brief_summary максимум 450 символов
- steps 4-7
- checklist 5-10
- post_ideas ровно 5
- comment_rules ровно 5
- не советуй нарушать правила Reddit, спам, обход банов, манипуляции голосами

Данные:
{json.dumps(data, ensure_ascii=False, indent=2)}
""".strip()

def build_reply_advice_prompt(owner, comment):
    return f"""
Ты помогаешь автору Reddit-поста вручную решать, стоит ли отвечать на новый комментарий.

Нужно вернуть ТОЛЬКО JSON:
{{
  "should_reply": "yes|maybe|no",
  "priority": "high|medium|low",
  "best_time": "когда лучше отвечать",
  "reason": "почему",
  "angle": "какой угол ответа выбрать",
  "draft_reply": "короткий естественный черновик ответа",
  "alt_reply": "альтернативный более короткий или более тёплый вариант"
}}

Правила:
- ответ должен быть естественным, кратким и ручным
- не советуй спам, агрессию, ложь, манипуляции
- учитывай актуальность ответа по возрасту поста и комментария
- если поздно и пользы мало, можешь советовать не отвечать
- черновики до 300 символов каждый

Данные:
{json.dumps({"owner": owner, "comment": comment}, ensure_ascii=False, indent=2)}
""".strip()

def extract_json_object(text: str):
    if not text:
        raise ValueError("Пустой ответ модели")
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("Модель не вернула JSON")
    return json.loads(text[start:end+1])

def call_anthropic(api_key: str, model: str, prompt: str):
    body = {
        "model": model,
        "max_tokens": 1800,
        "temperature": 0.45,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    payload = json.loads(raw)
    blocks = payload.get("content", [])
    parts = [b.get("text", "") for b in blocks if b.get("type") == "text"]
    return extract_json_object("\n".join(parts).strip())

def call_gemini(api_key: str, model: str, prompt: str):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.45, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"content-type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    payload = json.loads(raw)
    candidates = payload.get("candidates", [])
    parts = []
    for cand in candidates:
        for part in cand.get("content", {}).get("parts", []):
            if "text" in part:
                parts.append(part["text"])
    return extract_json_object("\n".join(parts).strip())

def call_provider(provider: str, api_key: str, model: str, prompt: str):
    if provider == "gemini":
        return call_gemini(api_key, model, prompt)
    return call_anthropic(api_key, model, prompt)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/":
            return text_response(self, 200, HTML)

        if path == "/health":
            return json_response(self, 200, {"ok": True})

        if path == "/api/user":
            qs = urllib.parse.parse_qs(parsed.query)
            username = normalize_user(qs.get("username", [""])[0])
            listing_type = qs.get("type", [""])[0]
            if not username:
                return json_response(self, 400, {"ok": False, "error": "Не указан username"})
            try:
                items = fetch_reddit_listing(username, listing_type)
                return json_response(self, 200, {"ok": True, "items": items})
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return json_response(self, 404, {"ok": False, "error": "Пользователь не найден"})
                return json_response(self, 502, {"ok": False, "error": f"Reddit HTTP {e.code}"})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        if path == "/api/replies":
            qs = urllib.parse.parse_qs(parsed.query)
            username = normalize_user(qs.get("username", [""])[0])
            if not username:
                return json_response(self, 400, {"ok": False, "error": "Не указан username"})
            try:
                items = fetch_post_replies(username)
                return json_response(self, 200, {"ok": True, "items": items})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        if path == "/api/state":
            try:
                return json_response(self, 200, {"ok": True, "state": load_state()})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        return text_response(self, 404, "Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/analyze":
            try:
                data = read_json(self)
                provider = (data.get("provider") or "anthropic").strip()
                api_key = (data.get("api_key") or "").strip()
                model = (data.get("model") or ("gemini-2.5-flash" if provider == "gemini" else "claude-sonnet-4-6")).strip()
                focus = (data.get("focus") or "karma").strip()
                username = normalize_user(data.get("username") or "")
                posts = data.get("posts") or []
                comments = data.get("comments") or []
                is_followup = bool(data.get("is_followup"))
                progress = data.get("progress") or {}
                if not api_key:
                    return json_response(self, 400, {"ok": False, "error": "Не указан API key"})
                if not username:
                    return json_response(self, 400, {"ok": False, "error": "Не указан username"})
                prompt = build_strategy_prompt(username, posts, comments, focus, is_followup, progress)
                analysis = call_provider(provider, api_key, model, prompt)
                return json_response(self, 200, {"ok": True, "analysis": analysis})
            except urllib.error.HTTPError as e:
                try:
                    err_body = e.read().decode("utf-8", errors="replace")
                    parsed_err = json.loads(err_body)
                    message = parsed_err.get("error", {}).get("message") or parsed_err.get("error", {}).get("status") or f"Provider HTTP {e.code}"
                except Exception:
                    message = f"Provider HTTP {e.code}"
                return json_response(self, 502, {"ok": False, "error": message})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        if parsed.path == "/api/reply_advice":
            try:
                data = read_json(self)
                provider = (data.get("provider") or "anthropic").strip()
                api_key = (data.get("api_key") or "").strip()
                model = (data.get("model") or ("gemini-2.5-flash" if provider == "gemini" else "claude-sonnet-4-6")).strip()
                owner = normalize_user(data.get("owner") or "")
                comment = data.get("comment") or {}
                if not api_key:
                    return json_response(self, 400, {"ok": False, "error": "Не указан API key"})
                if not owner:
                    return json_response(self, 400, {"ok": False, "error": "Не указан owner"})
                prompt = build_reply_advice_prompt(owner, comment)
                advice = call_provider(provider, api_key, model, prompt)
                return json_response(self, 200, {"ok": True, "advice": advice})
            except urllib.error.HTTPError as e:
                try:
                    err_body = e.read().decode("utf-8", errors="replace")
                    parsed_err = json.loads(err_body)
                    message = parsed_err.get("error", {}).get("message") or parsed_err.get("error", {}).get("status") or f"Provider HTTP {e.code}"
                except Exception:
                    message = f"Provider HTTP {e.code}"
                return json_response(self, 502, {"ok": False, "error": message})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        if parsed.path == "/api/state":
            try:
                data = read_json(self)
                state = save_state(data)
                return json_response(self, 200, {"ok": True, "state": state})
            except Exception as e:
                return json_response(self, 500, {"ok": False, "error": str(e)})

        return json_response(self, 404, {"ok": False, "error": "Not found"})

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Open http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nStopped.")
