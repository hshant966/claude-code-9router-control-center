#!/usr/bin/env python3

import sys
from pathlib import Path
from urllib.parse import unquote

from flask import Flask, jsonify, render_template_string

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from control_center_core import (
    build_state,
    build_updated_settings,
    detect_active_preset,
    list_recent_backups,
    restart_router,
    rotate_account,
    start_router,
    stop_router,
    switch_to_preset,
    sync_accounts_to_router,
)


HOST = "127.0.0.1"
PORT = 5555

PAGE_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Local Control Center</title>
  <style>
    :root {
      --bg: #091111;
      --panel: rgba(17, 24, 24, 0.9);
      --panel-border: rgba(124, 142, 141, 0.14);
      --text: #edf6f0;
      --muted: #8ea39c;
      --green: #35c768;
      --gray: #5d6766;
      --line: rgba(255, 255, 255, 0.08);
      --danger: #f97373;
      --shadow: 0 30px 90px rgba(0, 0, 0, 0.4);
      --accent: #d97757;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(circle at top left, rgba(53, 199, 104, 0.18), transparent 32%),
        radial-gradient(circle at bottom right, rgba(100, 122, 120, 0.16), transparent 28%),
        linear-gradient(180deg, #081010 0%, #0d1515 100%);
      color: var(--text);
      font-family: "Segoe UI", "Noto Sans", sans-serif;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 28px 16px;
    }
    .shell {
      width: min(980px, 100%);
      background: var(--panel);
      border: 1px solid var(--panel-border);
      border-radius: 28px;
      box-shadow: var(--shadow);
      overflow: hidden;
    }
    .hero, .body { padding: 28px 30px; }
    .hero { border-bottom: 1px solid var(--line); }
    .eyebrow {
      margin: 0 0 12px;
      color: var(--muted);
      font-size: 11px;
      letter-spacing: 0.28em;
      text-transform: uppercase;
      font-weight: 700;
    }
    .hero-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    h1 { margin: 0; font-size: clamp(28px, 5vw, 40px); line-height: 0.96; letter-spacing: -0.05em; }
    .status-pill {
      padding: 11px 16px;
      border-radius: 999px;
      background: rgba(53, 199, 104, 0.12);
      border: 1px solid rgba(53, 199, 104, 0.24);
      color: #d4f9df;
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.12em;
    }
    .subtitle { margin: 14px 0 0; max-width: 760px; color: var(--muted); font-size: 15px; line-height: 1.6; }
    .message { display: none; margin-bottom: 18px; padding: 14px 16px; border-radius: 16px; font-size: 14px; line-height: 1.45; border: 1px solid transparent; }
    .message.success { display: block; color: #d8fbe2; background: rgba(53, 199, 104, 0.11); border-color: rgba(53, 199, 104, 0.22); }
    .message.error { display: block; color: #ffe2e2; background: rgba(249, 115, 115, 0.1); border-color: rgba(249, 115, 115, 0.22); }
    .grid { display: grid; gap: 18px; grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .panel {
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 18px;
      background: rgba(255,255,255,0.03);
    }
    .panel h3 {
      margin: 0 0 12px;
      font-size: 13px;
      color: var(--muted);
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }
    .row { display: flex; justify-content: space-between; gap: 12px; margin: 8px 0; color: var(--muted); }
    .row strong { color: var(--text); }
    .controls { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }
    button {
      border: 0;
      border-radius: 12px;
      padding: 10px 14px;
      font-weight: 700;
      cursor: pointer;
      color: #fff;
      background: var(--accent);
    }
    button.secondary { background: #3b4a49; }
    .switch-list { display: grid; gap: 14px; margin-top: 18px; }
    .switch-card {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 22px;
      background: rgba(255, 255, 255, 0.03);
      padding: 18px 20px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 18px;
      align-items: center;
    }
    .switch-card.active { border-color: rgba(53, 199, 104, 0.34); box-shadow: inset 0 0 0 1px rgba(53, 199, 104, 0.12); }
    .switch-card.disabled { opacity: 0.6; }
    .switch-meta h2 { margin: 0 0 6px; font-size: 20px; letter-spacing: -0.03em; }
    .switch-meta p { margin: 0; color: var(--muted); font-size: 14px; line-height: 1.45; }
    .account-label { display: block; margin-top: 4px; color: var(--green); font-size: 12px; font-weight: 600; }
    .switch-note { display: block; margin-top: 8px; color: var(--danger); font-size: 12px; font-weight: 700; letter-spacing: 0.06em; }
    .btn-rotate { margin-top: 10px; background: rgba(255,255,255,0.1); border: 1px solid var(--line); color: var(--text); padding: 6px 12px; border-radius: 8px; font-size: 12px; }
    .toggle { position: relative; width: 108px; height: 54px; border-radius: 999px; display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase; cursor: pointer; user-select: none; }
    .toggle.on { background: var(--green); }
    .toggle.off { background: var(--gray); }
    .toggle.disabled { background: #4a4f4f; cursor: default; }
    .backup-panel { margin-top: 26px; padding-top: 24px; border-top: 1px solid var(--line); }
    .backup-panel h3 { margin: 0 0 12px; font-size: 14px; color: var(--muted); letter-spacing: 0.2em; text-transform: uppercase; }
    .backup-list { display: grid; gap: 10px; }
    .backup-item { border-radius: 14px; border: 1px solid var(--line); background: rgba(255,255,255,0.03); padding: 12px 14px; display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; color: var(--muted); font-size: 13px; font-family: "DejaVu Sans Mono", monospace; }
    @media (max-width: 840px) {
      .grid { grid-template-columns: 1fr; }
      .switch-card { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <main class="shell">
    <section class="hero">
      <p class="eyebrow">Local Control Center</p>
      <div class="hero-top">
        <h1>Router and Account Control</h1>
        <div class="status-pill" id="active-pill">Active: Loading...</div>
      </div>
      <p class="subtitle">One local control plane for 9Router lifecycle, Claude presets, account sync, and manual account rotation.</p>
    </section>
    <section class="body">
      <div id="message" class="message"></div>
      <section class="grid">
        <div class="panel">
          <h3>Router</h3>
          <div class="row"><span>Status</span><strong id="router-status">Loading...</strong></div>
          <div class="row"><span>API</span><strong id="router-api">Loading...</strong></div>
          <div class="row"><span>Login</span><strong id="router-login">Loading...</strong></div>
          <div class="controls">
            <button onclick="routerAction('start')">Start</button>
            <button class="secondary" onclick="routerAction('restart')">Restart</button>
            <button class="secondary" onclick="routerAction('stop')">Stop</button>
            <button class="secondary" onclick="window.open('http://127.0.0.1:20128/login', '_blank')">Open Dashboard</button>
          </div>
        </div>
        <div class="panel">
          <h3>Accounts</h3>
          <div class="row"><span>Local Codex</span><strong id="codex-accounts">0</strong></div>
          <div class="row"><span>Router Codex</span><strong id="router-codex-accounts">0</strong></div>
          <div class="row"><span>Local Gemini</span><strong id="gemini-accounts">0</strong></div>
          <div class="row"><span>Router Gemini</span><strong id="router-gemini-accounts">0</strong></div>
          <div class="row"><span>Active Codex</span><strong id="active-codex">-</strong></div>
          <div class="row"><span>Active Gemini</span><strong id="active-gemini">-</strong></div>
          <div class="controls">
            <button onclick="syncAccounts()">Sync to 9Router</button>
          </div>
        </div>
      </section>
      <div id="switch-list" class="switch-list"></div>
      <section class="backup-panel">
        <h3>Recent Backups</h3>
        <div id="backup-list" class="backup-list"></div>
      </section>
    </section>
  </main>
  <script>
    const messageEl = document.getElementById("message");
    const activePillEl = document.getElementById("active-pill");
    const switchListEl = document.getElementById("switch-list");
    const backupListEl = document.getElementById("backup-list");
    let transientMessage = null;
    let currentState = { active_preset: "Loading...", presets: [], recent_backups: [], router: {}, accounts: {} };

    function showMessage(kind, text) {
      transientMessage = { kind, text };
      renderMessage();
    }
    function renderMessage() {
      if (!transientMessage) {
        messageEl.className = "message";
        messageEl.textContent = "";
        return;
      }
      messageEl.className = `message ${transientMessage.kind}`;
      messageEl.textContent = transientMessage.text;
    }
    function formatPresetDescription(preset) {
      if (!preset.configured) return "Not ready yet. Add at least one account first.";
      return `Route Claude through ${preset.name}.`;
    }
    function renderSwitches(presets) {
      switchListEl.innerHTML = "";
      presets.forEach((preset) => {
        const card = document.createElement("div");
        card.className = "switch-card";
        if (preset.active) card.classList.add("active");
        if (!preset.configured) card.classList.add("disabled");
        const toggleClass = preset.configured ? (preset.active ? "toggle on" : "toggle off") : "toggle disabled";
        const note = preset.configured ? "" : '<span class="switch-note">NOT CONFIGURED YET</span>';
        const accountInfo = preset.account ? `<span class="account-label">Active Account: ${preset.account}</span>` : "";
        const rotateBtn = (preset.configured && (preset.name === "Codex" || preset.name === "Gemini Bifrost"))
          ? `<button class="btn-rotate" onclick="rotatePreset('${preset.name}')">Next Account</button>`
          : "";
        card.innerHTML = `
          <div class="switch-meta">
            <h2>${preset.name}</h2>
            <p>${formatPresetDescription(preset)}</p>
            ${accountInfo}
            ${rotateBtn}
            ${note}
          </div>
          <div class="${toggleClass}" onclick="${preset.configured ? `switchPreset('${preset.name}')` : ""}">
            <span>${preset.active ? "ON" : "OFF"}</span>
          </div>
        `;
        switchListEl.appendChild(card);
      });
    }
    function renderBackups(backups) {
      backupListEl.innerHTML = "";
      backups.forEach((backup) => {
        const item = document.createElement("div");
        item.className = "backup-item";
        item.innerHTML = `<span>${backup.name}</span><span>${backup.path}</span>`;
        backupListEl.appendChild(item);
      });
    }
    function renderRouter(router) {
      document.getElementById("router-status").textContent = router.pm2_online ? "Online" : "Offline";
      document.getElementById("router-api").textContent = router.api_ready ? "Ready" : "Down";
      document.getElementById("router-login").textContent = router.require_login ? (router.has_stored_password ? "Stored password" : `Env: ${router.initial_password}`) : "Disabled";
    }
    function renderAccounts(accounts) {
      document.getElementById("codex-accounts").textContent = (accounts.codex_accounts || []).length;
      document.getElementById("router-codex-accounts").textContent = (accounts.router_codex_accounts || []).length;
      document.getElementById("gemini-accounts").textContent = (accounts.gemini_accounts || []).length;
      document.getElementById("router-gemini-accounts").textContent = (accounts.router_gemini_accounts || []).length;
      document.getElementById("active-codex").textContent = accounts.active_codex_account || "-";
      document.getElementById("active-gemini").textContent = accounts.active_gemini_account || "-";
    }
    function renderState(state) {
      currentState = JSON.parse(JSON.stringify(state));
      activePillEl.textContent = `Active: ${state.active_preset}`;
      renderRouter(state.router || {});
      renderAccounts(state.accounts || {});
      renderSwitches(state.presets || []);
      renderBackups(state.recent_backups || []);
    }
    function applyLocalSwitchState(name) {
      const next = JSON.parse(JSON.stringify(currentState));
      next.active_preset = name;
      next.presets = (next.presets || []).map((preset) => ({ ...preset, active: preset.name === name }));
      renderState(next);
    }
    function animateSwitchSelection(name) {
      const cards = Array.from(document.querySelectorAll(".switch-card"));
      const card = cards.find((item) => {
        const header = item.querySelector(".switch-meta h2");
        return header && header.textContent === name;
      });
      if (card && typeof card.animate === "function") {
        card.animate([{ transform: "translateY(0px)" }, { transform: "translateY(-2px)" }, { transform: "translateY(0px)" }], { duration: 260, easing: "ease-out" });
      }
    }
    async function postJson(url) {
      const response = await fetch(url, { method: "POST" });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || "Request failed");
      return payload;
    }
    async function refreshState() {
      try {
        const response = await fetch("/api/state", { cache: "no-store" });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "Failed to load state");
        renderState(payload);
      } catch (error) {
        showMessage("error", error.message);
      }
    }
    async function switchPreset(name) {
      try {
        applyLocalSwitchState(name);
        animateSwitchSelection(name);
        const payload = await postJson(`/api/switch/${encodeURIComponent(name)}`);
        showMessage("success", payload.message);
        renderState(payload.state);
      } catch (error) {
        showMessage("error", error.message);
      }
    }
    async function rotatePreset(name) {
      try {
        const payload = await postJson(`/api/rotate/${encodeURIComponent(name)}`);
        showMessage("success", payload.message);
        await refreshState();
      } catch (error) {
        showMessage("error", error.message);
      }
    }
    async function routerAction(action) {
      try {
        const payload = await postJson(`/api/router/${action}`);
        showMessage("success", payload.message);
        await refreshState();
      } catch (error) {
        showMessage("error", error.message);
      }
    }
    async function syncAccounts() {
      try {
        const payload = await postJson("/api/accounts/sync");
        showMessage("success", payload.message);
        await refreshState();
      } catch (error) {
        showMessage("error", error.message);
      }
    }
    refreshState();
    setInterval(refreshState, 5000);
  </script>
</body>
</html>
"""

app = Flask(__name__)


def error_response(message, status_code):
    response = jsonify({"error": message})
    response.status_code = status_code
    return response


@app.get("/")
def index():
    return render_template_string(PAGE_TEMPLATE)


@app.get("/api/state")
def api_state():
    try:
        return jsonify(build_state())
    except Exception as exc:
        return error_response(str(exc), 500)


@app.post("/api/switch/<path:preset_name>")
def api_switch(preset_name):
    try:
        return jsonify(switch_to_preset(unquote(preset_name)))
    except Exception as exc:
        return error_response(str(exc), 500)


@app.post("/api/rotate/<path:preset_name>")
def api_rotate(preset_name):
    decoded_name = unquote(preset_name)
    account = rotate_account(decoded_name)
    if not account:
        return error_response("No other accounts found or rotation failed", 404)
    return jsonify({"message": f"Rotated to {account} for {decoded_name}", "account": account})


@app.post("/api/router/<action>")
def api_router(action):
    actions = {"start": start_router, "stop": stop_router, "restart": restart_router}
    if action not in actions:
        return error_response("Unknown router action", 404)
    result = actions[action]()
    status_code = 200 if result["ok"] else 500
    response = jsonify(result)
    response.status_code = status_code
    return response


@app.post("/api/accounts/sync")
def api_sync_accounts():
    result = sync_accounts_to_router()
    status_code = 200 if result["ok"] else 500
    response = jsonify(result)
    response.status_code = status_code
    return response


if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=False)
