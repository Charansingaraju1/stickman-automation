function buildWebDashboardHtml() {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>StickNation • Control Room</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;background:#fafafa;color:#111827;font-family:Arial,Helvetica,sans-serif;padding:28px 20px 56px;line-height:1.5}
  .wrap{max-width:1100px;margin:0 auto}
  .hdr{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;padding-bottom:18px;border-bottom:1px solid #e5e7eb;margin-bottom:22px}
  .title{font-size:22px;font-weight:700;margin:0;color:#111827}
  .sub{font-size:13px;color:#6b7280;margin-top:4px}
  .hdr-r{display:flex;gap:10px;align-items:center}
  .orange-pill{display:inline-flex;align-items:center;gap:7px;background:#fff7ed;border:1px solid #fed7aa;color:#c2410c;padding:7px 13px;border-radius:999px;font-size:12px;font-weight:700}
  .dot{width:8px;height:8px;border-radius:50%;background:#f38020}
  .btn{background:#ffffff;color:#111827;border:1px solid #d1d5db;padding:8px 14px;border-radius:8px;font-size:13px;font-weight:700;cursor:pointer}
  .btn:hover{border-color:#f38020;color:#c2410c}

  .mcard{background:#ffffff;border:1px solid #e5e7eb;border-top:4px solid #f38020;border-radius:12px;padding:18px 20px;margin-bottom:20px}
  .mcard-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px}
  .mtitle{font-size:16px;font-weight:700;color:#111827}
  .msub{font-size:12.5px;color:#6b7280;margin-top:2px}
  .mgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
  @media(max-width:760px){.mgrid{grid-template-columns:1fr}}
  .mbox{background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:14px}
  .mbox-hdr{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
  .mlbl{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#c2410c;font-weight:700}
  .mpct{font-size:12px;font-weight:700;color:#f38020}
  .mnum{font-size:24px;font-weight:700;color:#111827;margin:4px 0}
  .mmeta{font-size:12px;color:#4b5563}
  .pbar{height:8px;background:#ffffff;border:1px solid #fed7aa;border-radius:999px;overflow:hidden;margin-top:10px}
  .pfill{height:100%;background:#f38020;min-width:4px;border-radius:999px}

  .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:26px}
  @media(max-width:860px){.kpis{grid-template-columns:repeat(2,1fr)}}
  .kpi{background:#ffffff;border:1px solid #e5e7eb;border-radius:10px;padding:14px 16px}
  .kpi .lbl{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#6b7280;font-weight:700}
  .kpi .val{font-size:20px;font-weight:700;color:#111827;margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .kpi .hint{font-size:12px;color:#6b7280;margin-top:2px}

  .sec-h{font-size:18px;font-weight:700;color:#111827;margin:0 0 14px}
  .tier-wrap{margin-bottom:20px}
  .tier-hdr{display:flex;align-items:center;gap:8px;font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#6b7280;font-weight:700;margin:0 0 10px}
  .tier-bar{height:1px;flex:1;background:#e5e7eb}
  .tier-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}

  .acard{background:#ffffff;border:1px solid #e5e7eb;border-radius:10px;padding:16px;text-align:left;display:flex;flex-direction:column;justify-content:space-between;gap:12px}
  .acard.active{background:#fff7ed;border-color:#f38020}
  .acard-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}
  .aname{font-size:15px;font-weight:700;color:#111827}
  .abadge{font-size:11px;font-weight:700;padding:3px 9px;border-radius:6px;background:#ffffff;border:1px solid #e5e7eb;color:#4b5563}
  .acard.active .abadge{border-color:#fed7aa;color:#c2410c}
  .asummary{font-size:13px;color:#4b5563;line-height:1.45}
  .vbtn{align-self:flex-start;background:#ffffff;color:#c2410c;border:1px solid #fed7aa;padding:7px 14px;border-radius:7px;font-size:12.5px;font-weight:700;cursor:pointer}
  .vbtn:hover{border-color:#f38020}
  .vbtn.open{background:#f38020;color:#ffffff;border-color:#f38020}

  .inspector{background:#ffffff;border:1px solid #fed7aa;border-left:4px solid #f38020;border-radius:10px;padding:18px;margin-top:14px}
  .insp-head{display:flex;justify-content:space-between;align-items:center;gap:10px;padding-bottom:12px;border-bottom:1px solid #f3f4f6;margin-bottom:14px}
  .insp-title{font-size:17px;font-weight:700;color:#111827}
  .insp-stack{display:flex;flex-direction:column;gap:12px}
  .ibox{background:#fafafa;border:1px solid #e5e7eb;border-radius:8px;padding:13px 15px}
  .ibox h3{margin:0 0 6px;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:#c2410c;font-weight:700}
  .ibox p,.ibox ul{margin:0;font-size:13.5px;color:#1f2937}
  .ibox ul{padding-left:18px;display:flex;flex-direction:column;gap:5px}

  .tabs-card{background:#ffffff;border:1px solid #e5e7eb;border-radius:12px;overflow:hidden;margin-top:24px}
  .tabs-bar{display:flex;flex-wrap:wrap;gap:6px;padding:12px 16px;border-bottom:1px solid #e5e7eb;background:#fafafa}
  .tab{background:transparent;color:#6b7280;border:1px solid transparent;padding:7px 13px;border-radius:7px;font-size:13px;font-weight:700;cursor:pointer}
  .tab.active{background:#ffffff;color:#f38020;border-color:#fed7aa}
  .tbl-wrap{overflow-x:auto}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{text-align:left;padding:11px 16px;border-bottom:1px solid #f3f4f6}
  th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#6b7280;background:#ffffff}
  tr:last-child td{border-bottom:0}
  a{color:#c2410c;text-decoration:none}a:hover{text-decoration:underline}
  .foot{margin-top:18px;font-size:12px;color:#6b7280;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
</style>
</head>
<body>
<div class="wrap">
  <div class="hdr">
    <div>
      <h1 class="title">StickNation • Control Room</h1>
      <div class="sub">5 Core Cloud Agents + 2 Safety Guards • Clean White &amp; Cloudflare Orange Console</div>
    </div>
    <div class="hdr-r">
      <span class="orange-pill"><span class="dot"></span>$0.00 FREE TIER</span>
      <button class="btn" onclick="loadLive()">↻ Refresh Live Data</button>
    </div>
  </div>

  <section class="mcard" id="monetization">
    <div class="mcard-top">
      <div>
        <div class="mtitle">YouTube Partner Program • Monetization Goal Tracker</div>
        <div class="msub">First Goal (Fan Funding): <b>500 subscribers</b> + <b>3M Shorts views (90d)</b> • Full Ad Share: <b>1,000 subscribers</b> + <b>10M Shorts views (90d)</b></div>
      </div>
      <span class="orange-pill" id="ypp-stage">Syncing exact YouTube counts...</span>
    </div>
    <div class="mgrid" id="monetization-grid">
      <div class="mbox"><div class="mlbl">Subscribers vs First Goal</div><div class="mnum">Loading...</div></div>
      <div class="mbox"><div class="mlbl">Total Views vs First Goal</div><div class="mnum">Loading...</div></div>
    </div>
  </section>

  <div class="kpis" id="kpis">
    <div class="kpi"><div class="lbl">Loading</div><div class="val">Syncing...</div></div>
  </div>

  <h2 class="sec-h">Agents</h2>
  <div id="crew-layers"></div>

  <div class="tabs-card">
    <div class="tabs-bar">
      <button class="tab active" id="tab-shorts" onclick="setTab('shorts')">YouTube Shorts Performance</button>
      <button class="tab" id="tab-runs" onclick="setTab('runs')">Cloud Actions History</button>
      <button class="tab" id="tab-commits" onclick="setTab('commits')">Recent System Changes</button>
    </div>
    <div class="tbl-wrap"><table id="data-table"></table></div>
  </div>

  <div class="foot">
    <span id="updated">Connecting to Cloudflare edge...</span>
    <span>Cloudflare Workers Free + GitHub Actions Free • 0% Laptop Dependency</span>
  </div>
</div>

<script>
let STATE = { yt: {}, gh: {}, selectedId: 'security_agent', tab: 'shorts', agents: [] };

function buildAgents(d) {
  const yt = d.yt || {}, gh = d.gh || {};
  const commits = gh.commits || [], uploaded = gh.uploaded || [], readyCnt = (gh.readyOnDeck || []).length;
  const lastRun = gh.lastRun ? (gh.lastRun.conclusion || gh.lastRun.status) + ' (' + gh.lastRun.name + ')' : 'idle';
  const topTitle = yt.topShort ? yt.topShort.title + ' (' + yt.topShort.viewsText + ')' : 'N/A';
  const commitBullets = commits.slice(0, 3).map(c => c.sha + ' — ' + c.msg);

  return [
    {
      tier: 'Core 5 Production Agents',
      id: 'c_assistant',
      name: '1. C Assistant',
      badge: 'Team Lead',
      summary: 'Coordinates daily handoffs across the crew and sends 7:00 PM IST Telegram briefs.',
      now: 'Coordinating crew specialists, tracking ' + readyCnt + ' ready Shorts in queue, and dispatching updates when triggers complete.',
      past: commitBullets.slice(0, 2).length ? commitBullets.slice(0, 2) : ['Coordinating repository runs and cloud alerts.'],
      why: 'Gives you one command interface across scripts, rendering, publishing, and growth telemetry.'
    },
    {
      tier: 'Core 5 Production Agents',
      id: 'script_agent',
      name: '2. Scriptwriter',
      badge: '17-28s Hooks',
      summary: 'Writes 17–28s open-loop stickman hooks, curiosity #shorts titles, and plain US beats.',
      now: 'Applying 100-point topic scoring, live US Category-28 trends, and character-first 0-2s openings with zero medical jargon.',
      past: ['Top Short performer: ' + topTitle + '.'],
      why: 'Prevents early swipes and mid-video 0:05-0:08 anatomy drop-offs.'
    },
    {
      tier: 'Core 5 Production Agents',
      id: 'editor',
      name: '3. Editor',
      badge: 'Render Ready',
      summary: 'Renders 9:16 B&W + selective-color vector Shorts, 16:9 compilations, -14 LUFS audio, and captions.',
      now: 'Running Remotion ZackStickmanShort & CloudShort compositions plus FFprobe QC gating before upload.',
      past: ['Built automated 9:16 queue & 16:9 compilation builder in renderers/.'],
      why: 'Maintains fast visual pacing, readable safe-zone text, and audio loudness parity without local laptop load.'
    },
    {
      tier: 'Core 5 Production Agents',
      id: 'publisher',
      name: '4. Publisher',
      badge: readyCnt ? readyCnt + ' Queued' : 'Queue Clear',
      summary: 'Runs pre-upload FFprobe QC, YPP compliance checks, and publishes at US peak slots (01:00 & 18:00 UTC).',
      now: 'Monitoring ' + readyCnt + ' ready Shorts for live US schedule slots (' + lastRun + ').',
      past: ['Published ' + uploaded.length + ' Shorts tracked in uploaded_history.json.'],
      why: 'Prevents duplicate templates, thin descriptions, and silent/corrupt uploads.'
    },
    {
      tier: 'Core 5 Production Agents',
      id: 'social_manager',
      name: '5. Social Manager',
      badge: 'YT + IG Sync',
      summary: 'Tracks exact YouTube channel subscribers/views, cross-posts IG Reels, and feeds Studio analytics back.',
      now: 'Monitoring @StickNationDaily (' + (yt.subscribers || '0 subscribers') + ', ' + (yt.channelTotalViews || '0 views') + ').',
      past: ['Cross-posting workflow wired in upload_to_instagram.py with pinned comment automation.'],
      why: 'Connects live YouTube & Instagram audience counts back into topic selection and monetization milestones.'
    },
    {
      tier: 'Automated Safety & Cost Guards',
      id: 'watchdog',
      name: '6. Watchdog',
      badge: '$0.00 Guard',
      summary: 'Locks GitHub Models to free endpoints and halts pipelines via BillingHaltError if paid triggers appear.',
      now: 'Enforcing $0 free-tier lock across GitHub Actions, Cloudflare Workers Free, EdgeTTS, and FFmpeg.',
      past: ['Verified zero-cost guardrails in agents/run_agents.py --self-test.'],
      why: 'Guarantees zero accidental API charges while automating daily workflows.'
    },
    {
      tier: 'Automated Safety & Cost Guards',
      id: 'security_agent',
      name: '7. Security',
      badge: 'Secrets Clean',
      summary: 'Audits .gitignore rules, blocks token leaks, and prevents unauthorized auto-uploads.',
      now: 'Enforcing .env, token.json, and client_secret.json isolation plus Worker secret bindings.',
      past: ['Passed repository regex scan across Python agents, renderers, Worker, and workflows.', 'Rotated Telegram BOT_TOKEN and enforced secret-only bindings.'],
      why: 'Protects YouTube, Telegram, and Meta access from public exposure or unintended publishing.'
    }
  ];
}

function renderMonetization(yt) {
  const subs = Number(yt.subscriberCount || 0);
  const officialViews = Number(yt.channelTotalViewsCount || 0);
  const sumShorts = Number(yt.sumShortsViews || 0);

  const firstSubsGoal = 500;
  const fullSubsGoal = 1000;
  const firstShortsViewsGoal = 3000000;

  const subsPctFirst = Math.min(100, (subs / firstSubsGoal) * 100);
  const viewsPctFirst = Math.min(100, (officialViews / firstShortsViewsGoal) * 100);
  document.getElementById('ypp-stage').textContent =
    subs >= fullSubsGoal ? 'Tier 2 Sub Goal Met' : subs >= firstSubsGoal ? 'Tier 1 Sub Goal Met' : 'Stage: Building First 500 Subs';

  document.getElementById('monetization-grid').innerHTML =
    '<div class="mbox">' +
      '<div class="mbox-hdr"><span class="mlbl">Subscribers (First Goal: 500 • Full YPP: 1,000)</span><span class="mpct">' + subsPctFirst.toFixed(2) + '%</span></div>' +
      '<div class="mnum">' + subs.toLocaleString() + ' <span style="font-size:14px;color:#6b7280;font-weight:600">/ 500 (First Goal)</span></div>' +
      '<div class="mmeta">Exact YouTube count: <b>' + (yt.subscribers || 'Unavailable') + '</b> • ' + Math.max(0, firstSubsGoal - subs).toLocaleString() + ' needed for Tier 1 • ' + Math.max(0, fullSubsGoal - subs).toLocaleString() + ' for Full Ad Share</div>' +
      '<div class="pbar"><div class="pfill" style="width:' + Math.max(subs > 0 ? 2 : 0, subsPctFirst) + '%"></div></div>' +
    '</div>' +
    '<div class="mbox">' +
      '<div class="mbox-hdr"><span class="mlbl">Total Views (First Goal: 3M Shorts Views / 90d)</span><span class="mpct">' + viewsPctFirst.toFixed(4) + '%</span></div>' +
      '<div class="mnum">' + officialViews.toLocaleString() + ' <span style="font-size:14px;color:#6b7280;font-weight:600">/ 3,000,000 (First Goal)</span></div>' +
      '<div class="mmeta">Official /about: <b>' + (yt.channelTotalViews || 'Unavailable') + '</b> (Sum across ' + (yt.shorts || []).length + ' Shorts: <b>' + sumShorts.toLocaleString() + '</b>) • Full Ad Share: 10M</div>' +
      '<div class="pbar"><div class="pfill" style="width:' + Math.max(officialViews > 0 ? 1.5 : 0, viewsPctFirst) + '%"></div></div>' +
    '</div>';
}

function renderCrew() {
  const tiers = [...new Set(STATE.agents.map(a => a.tier))];
  document.getElementById('crew-layers').innerHTML = tiers.map(tier => {
    const group = STATE.agents.filter(a => a.tier === tier);
    const cards = group.map(a => {
      const open = a.id === STATE.selectedId;
      return '<div class="acard ' + (open ? 'active' : '') + '">' +
        '<div>' +
          '<div class="acard-top"><span class="aname">' + a.name + '</span><span class="abadge">' + a.badge + '</span></div>' +
          '<div class="asummary">' + a.summary + '</div>' +
        '</div>' +
        '<button class="vbtn ' + (open ? 'open' : '') + '" data-agent="' + a.id + '" onclick="toggleAgent(this.dataset.agent)">' + (open ? 'Hide Details' : 'View') + '</button>' +
      '</div>';
    }).join('');

    const activeInRow = group.find(a => a.id === STATE.selectedId);
    const inspHtml = activeInRow
      ? '<div class="inspector">' +
          '<div class="insp-head"><span class="insp-title">' + activeInRow.name + ' — Details</span><button class="btn" onclick="toggleAgent(null)">Close</button></div>' +
          '<div class="insp-stack">' +
            '<div class="ibox"><h3>Doing Right Now</h3><p>' + activeInRow.now + '</p></div>' +
            '<div class="ibox"><h3>Did In The Past</h3><ul>' + activeInRow.past.map(p => '<li>' + p + '</li>').join('') + '</ul></div>' +
            '<div class="ibox"><h3>Why It Matters</h3><p>' + activeInRow.why + '</p></div>' +
          '</div>' +
        '</div>'
      : '';

    return '<div class="tier-wrap"><div class="tier-hdr"><span>' + tier + '</span><span class="tier-bar"></span></div><div class="tier-grid">' + cards + '</div>' + inspHtml + '</div>';
  }).join('');
}

function toggleAgent(id) {
  STATE.selectedId = (id === STATE.selectedId || id === null) ? null : id;
  renderCrew();
}

function setTab(t) {
  STATE.tab = t;
  ['shorts','runs','commits'].forEach(k => document.getElementById('tab-' + k).classList.toggle('active', k === t));
  renderTable();
}

function renderTable() {
  const el = document.getElementById('data-table');
  if (STATE.tab === 'shorts') {
    el.innerHTML = '<tr><th>#</th><th>Short Title</th><th>Live Views</th></tr>' +
      (STATE.yt.shorts || []).map((s, i) =>
        '<tr><td>' + (i + 1) + '</td><td><a target="_blank" href="https://youtube.com/shorts/' + s.id + '">' + s.title + '</a></td><td><b>' + s.viewsText + '</b></td></tr>'
      ).join('');
  } else if (STATE.tab === 'runs') {
    el.innerHTML = '<tr><th>Workflow</th><th>Outcome</th><th>Trigger</th><th>Started (UTC)</th></tr>' +
      (STATE.gh.runs || []).map(r =>
        '<tr><td><a target="_blank" href="' + r.html_url + '">' + r.name + '</a></td><td><b>' + (r.conclusion || r.status) + '</b></td><td>' + r.event + '</td><td>' + (r.created_at || '').slice(0,16).replace('T',' ') + '</td></tr>'
      ).join('');
  } else {
    el.innerHTML = '<tr><th>Commit</th><th>Description</th><th>Timestamp (UTC)</th></tr>' +
      (STATE.gh.commits || []).map(c =>
        '<tr><td><code>' + c.sha + '</code></td><td>' + c.msg + '</td><td>' + (c.date || '').slice(0,16).replace('T',' ') + '</td></tr>'
      ).join('');
  }
}

async function loadLive() {
  try {
    const res = await fetch('/?check=live');
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const d = await res.json();
    STATE.yt = d.yt || {};
    STATE.gh = d.gh || {};
    STATE.agents = buildAgents(d);

    renderMonetization(STATE.yt);

    const qCnt = (STATE.gh.readyOnDeck || []).length;
    const pubCnt = (STATE.gh.uploaded || []).length;
    const lastRun = STATE.gh.lastRun ? (STATE.gh.lastRun.conclusion || STATE.gh.lastRun.status).toUpperCase() : 'IDLE';
    const topV = STATE.yt.topShort ? STATE.yt.topShort.viewsText : '—';

    document.getElementById('kpis').innerHTML = [
      ['YouTube Subscribers', STATE.yt.subscribers || '—', (STATE.yt.videoCount || '—') + ' total'],
      ['YouTube Total Views', STATE.yt.channelTotalViews || '—', 'Shorts sum: ' + Number(STATE.yt.sumShortsViews || 0).toLocaleString()],
      ['Top Outlier Short', topV, STATE.yt.topShort ? STATE.yt.topShort.title : 'N/A'],
      ['Upload Pipeline', pubCnt + ' Published', qCnt + ' queued • ' + lastRun]
    ].map(([l,v,h]) => '<div class="kpi"><div class="lbl">' + l + '</div><div class="val">' + v + '</div><div class="hint">' + h + '</div></div>').join('');

    renderCrew();
    renderTable();
    document.getElementById('updated').textContent = 'Synced live at ' + new Date().toLocaleTimeString() + ' • @StickNationDaily';
  } catch (err) {
    document.getElementById('updated').textContent = 'Sync warning: ' + (err && err.message ? err.message : 'fetch error');
  }
}

loadLive();
setInterval(loadLive, 30000);
</script>
</body></html>`;
}

const GH_REPO = "Charansingaraju1/stickman-automation";
const YT_HANDLE = "@StickNationDaily";

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function parseViewNum(text) {
  if (!text) return 0;
  const s = String(text).toLowerCase().replace(/,/g, "").trim();
  if (s.includes("no views")) return 0;
  const m = s.match(/([\d.]+)\s*([kmb])?/);
  if (!m) return 0;
  let n = parseFloat(m[1]);
  if (m[2] === "k") n *= 1e3;
  else if (m[2] === "m") n *= 1e6;
  else if (m[2] === "b") n *= 1e9;
  return Math.round(n);
}

function safeFetch(url, opts = {}) {
  return fetch(url, opts).catch(() => ({ ok: false, status: 0, text: async () => "", json: async () => null }));
}

async function fetchYouTubeLive() {
  const headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Cookie": "SOCS=CAESEwgDEgk0ODE3Nzk3MjQaAmVuIAEaBgiA_LyaBg"
  };

  const [aboutRes, shortsRes] = await Promise.all([
    safeFetch(`https://www.youtube.com/${YT_HANDLE}/about`, { headers }),
    safeFetch(`https://www.youtube.com/${YT_HANDLE}/shorts`, { headers })
  ]);

  const [aboutHtml, shortsHtml] = await Promise.all([
    aboutRes.ok ? aboutRes.text() : "",
    shortsRes.ok ? shortsRes.text() : ""
  ]);

  const subMatch = aboutHtml.match(/"subscriberCountText"\s*:\s*[^}]*"([^"]*subscriber[^"]*)"/i);
  const viewsMatch = aboutHtml.match(/"viewCountText"\s*:\s*"([^"]*view[^"]*)"/i);
  const vidsMatch = aboutHtml.match(/"videoCountText"\s*:\s*"([^"]*video[^"]*)"/i);

  const shorts = [];
  const seen = new Set();
  const itemRegex = /"entityId"\s*:\s*"shorts-shelf-item-([^"]+)"[\s\S]{0,1200}?"accessibilityText"\s*:\s*"((?:[^"\\]|\\.)*)"/g;
  let m;
  for (const src of [shortsHtml, aboutHtml]) {
    if (src === aboutHtml && shorts.length > 0) break;
    while ((m = itemRegex.exec(src)) !== null) {
      const id = m[1];
      if (seen.has(id)) continue;
      seen.add(id);
      const acc = m[2].replace(/\\"/g, '"').replace(/\\u0026/g, "&");
      const vm = acc.match(/^(.*),\s*(No views|[\d.,]+\s*[KMBkmb]?\s*views?)\s*-\s*play Short$/i);
      const title = vm ? vm[1].trim() : acc.replace(/\s*-\s*play Short$/i, "");
      const viewsText = vm ? vm[2].trim() : "0 views";
      shorts.push({ id, title, viewsText, views: parseViewNum(viewsText) });
    }
  }

  const sumViews = shorts.reduce((acc, s) => acc + s.views, 0);
  const topShort = shorts.reduce((best, s) => (!best || s.views > best.views ? s : best), null);
  const subscribers = subMatch ? subMatch[1] : "Unavailable";
  const channelTotalViews = viewsMatch ? viewsMatch[1] : `${sumViews} views`;

  return {
    subscribers,
    subscriberCount: parseViewNum(subscribers),
    channelTotalViews,
    channelTotalViewsCount: parseViewNum(channelTotalViews),
    sumShortsViews: sumViews,
    videoCount: vidsMatch ? vidsMatch[1] : `${shorts.length} videos`,
    shorts,
    topShort
  };
}

async function fetchGitHubQueue(env) {
  const ghHeaders = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "StickNation-Cloudflare-Bot"
  };
  if (env?.GH_TOKEN) {
    ghHeaders["Authorization"] = `Bearer ${env.GH_TOKEN}`;
  }
  const rawBust = Date.now();
  const [histRes, queueRes, pyRes, igRes, runsRes, commitsRes] = await Promise.all([
    safeFetch(`https://raw.githubusercontent.com/${GH_REPO}/main/uploaded_history.json?t=${rawBust}`),
    safeFetch(`https://raw.githubusercontent.com/${GH_REPO}/main/cloud_queue.json?t=${rawBust}`),
    safeFetch(`https://raw.githubusercontent.com/${GH_REPO}/main/upload_to_youtube.py?t=${rawBust}`),
    safeFetch(`https://raw.githubusercontent.com/${GH_REPO}/main/memory/IG_ANALYTICS.json?t=${rawBust}`),
    safeFetch(`https://api.github.com/repos/${GH_REPO}/actions/runs?per_page=8`, { headers: ghHeaders }),
    safeFetch(`https://api.github.com/repos/${GH_REPO}/commits?per_page=8`, { headers: ghHeaders })
  ]);

  const uploaded = histRes.ok ? await histRes.json() : [];
  const cloudQueue = queueRes.ok ? await queueRes.json() : [];
  const pyText = pyRes.ok ? await pyRes.text() : "";
  const ig = igRes.ok ? await igRes.json() : null;
  const runsJson = runsRes.ok ? await runsRes.json() : {};
  const lastRun = runsJson.workflow_runs?.[0] || null;

  const seenIds = new Set();
  const rawItems = [];
  const blockRegex = /\{\s*"id":\s*"([^"]+)"[\s\S]*?"filenames":\s*\[([^\]]+)\][\s\S]*?"title":\s*"([^"]+)"/g;
  let bm;
  while ((bm = blockRegex.exec(pyText)) !== null) {
    const id = bm[1];
    seenIds.add(id);
    const files = [...bm[2].matchAll(/"([^"]+)"/g)].map(x => x[1]);
    rawItems.push({ id, files, title: bm[3], isUploaded: uploaded.includes(id) });
  }
  for (const q of (Array.isArray(cloudQueue) ? cloudQueue : [])) {
    if (!q?.id || seenIds.has(q.id)) continue;
    seenIds.add(q.id);
    rawItems.push({ id: q.id, files: q.filenames || [], title: q.title, isUploaded: uploaded.includes(q.id) });
  }

  // Verify un-uploaded MP4 presence via CDN raw HEAD checks (immune to 60/hr GitHub REST API rate limits)
  const queueItems = await Promise.all(rawItems.map(async (item) => {
    if (item.isUploaded || !item.files.length) return { ...item, hasFile: item.isUploaded };
    const checks = await Promise.all(item.files.map(fn =>
      fetch(`https://raw.githubusercontent.com/${GH_REPO}/main/videos/${encodeURIComponent(fn)}?t=${rawBust}`, { method: "HEAD" })
        .then(r => r.ok)
        .catch(() => false)
    ));
    return { ...item, hasFile: checks.some(Boolean) };
  }));

  const readyOnDeck = queueItems.filter(q => !q.isUploaded && q.hasFile);
  const pendingRender = queueItems.filter(q => !q.isUploaded && !q.hasFile);

  const commitsRaw = commitsRes.ok ? await commitsRes.json() : [];
  const commits = Array.isArray(commitsRaw) ? commitsRaw.slice(0, 8).map(c => ({
    sha: (c.sha || "").slice(0, 7),
    msg: (c.commit?.message || "").split("\n")[0],
    date: c.commit?.author?.date || ""
  })) : [];
  return { uploaded, readyOnDeck, pendingRender, lastRun, runs: (runsJson.workflow_runs || []).slice(0, 8), commits, ig };
}

function buildDashHtml(yt, gh) {
  let msg = `📊 <b>STICKNATION LIVE CHANNEL DASHBOARD</b>\n`;
  msg += `━━━━━━━━━━━━━━━━━━━━━━\n`;
  msg += `👤 <b>Channel:</b> <a href="https://youtube.com/@StickNationDaily">@StickNationDaily</a>\n`;
  msg += `👥 <b>Subscribers:</b> <code>${esc(yt.subscribers)}</code> (Goal 1: 500 | Full YPP: 1,000)\n`;
  msg += `👀 <b>Official Total Views:</b> <code>${esc(yt.channelTotalViews)}</code>`;
  if (yt.sumShortsViews > 0) {
    msg += ` (Live Shorts sum: <code>${yt.sumShortsViews.toLocaleString()}</code>)`;
  }
  msg += `\n🎬 <b>Total Videos:</b> <code>${esc(yt.videoCount)}</code>\n`;
  if (gh.ig && gh.ig.ok) {
    msg += `📱 <b>Instagram (@${esc(gh.ig.username || "stick_man_nation")}):</b> <code>${gh.ig.followers || 0}</code> followers • <code>${gh.ig.media_count || 0}</code> Reels • <code>${gh.ig.total_likes || 0}</code> likes\n`;
  }
  if (yt.topShort) {
    msg += `🔥 <b>Top Performer:</b> <a href="https://youtube.com/shorts/${yt.topShort.id}">${esc(yt.topShort.title)}</a> (<code>${esc(yt.topShort.viewsText)}</code>)\n`;
  }
  msg += `\n🚀 <b>Cloud Queue (${gh.readyOnDeck.length} Ready on Deck):</b>\n`;
  gh.readyOnDeck.forEach((q, i) => {
    msg += `• Next #${i + 1}: <b>${esc(q.title)}</b>\n`;
  });
  return msg;
}

async function dispatchWorkflow(env, workflowFile, label) {
  if (!env?.GH_TOKEN) {
    return `⚠️ Missing Cloudflare secret <code>GH_TOKEN</code> for manual Telegram dispatches.\n\n` +
      `• <b>Good news:</b> Your scheduled uploads (<code>01:00</code> &amp; <code>18:00 UTC</code>) still run automatically on GitHub.\n` +
      `• To enable <code>/upload</code>, add a fine-grained GitHub token (<i>Actions: Read &amp; Write</i>) as <code>GH_TOKEN</code> in Cloudflare Worker Settings -> Variables and Secrets.`;
  }
  const ghResp = await fetch(`https://api.github.com/repos/${GH_REPO}/actions/workflows/${workflowFile}/dispatches`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.GH_TOKEN}`,
      "Accept": "application/vnd.github.v3+json",
      "User-Agent": "StickNation-Cloudflare-Bot"
    },
    body: JSON.stringify({ ref: "main" })
  });
  return ghResp.status === 204
    ? `🚀 <b>${esc(label)} Dispatched!</b>`
    : `⚠️ <b>GitHub Dispatch (${esc(workflowFile)}) returned status ${ghResp.status}.</b>`;
}

export { buildWebDashboardHtml, dispatchWorkflow, parseViewNum };

export default {
  async fetch(request, env) {
    if (request.method !== "POST") {
      const url = new URL(request.url);
      if (url.searchParams.get("check") === "live") {
        const [yt, gh] = await Promise.all([
          fetchYouTubeLive().catch(() => ({ subscribers: "Unavailable", subscriberCount: 0, channelTotalViews: "Unavailable", channelTotalViewsCount: 0, sumShortsViews: 0, videoCount: "0 videos", shorts: [], topShort: null })),
          fetchGitHubQueue(env).catch(() => ({ uploaded: [], readyOnDeck: [], pendingRender: [], lastRun: null, runs: [], commits: [], ig: null }))
        ]);
        return new Response(JSON.stringify({ yt, gh }, null, 2), {
          status: 200,
          headers: { "Content-Type": "application/json" }
        });
      }
      return new Response(buildWebDashboardHtml(), { status: 200, headers: { "Content-Type": "text/html; charset=utf-8" } });
    }

    const botToken = env?.BOT_TOKEN || "";
    const allowedChatId = Number(env?.ALLOWED_CHAT_ID || 6236827164);
    if (!botToken) {
      return new Response("Missing BOT_TOKEN secret", { status: 500 });
    }

    try {
      const update = await request.json();
      if (!update.message || !update.message.text) {
        return new Response("OK", { status: 200 });
      }
      const chatId = update.message.chat.id;
      if (chatId !== allowedChatId) {
        return new Response("Unauthorized", { status: 200 });
      }

      const lower = update.message.text.trim().toLowerCase();
      let replyHtml = "";

      if (lower.startsWith("/dash") || lower === "dash") {
        const [yt, gh] = await Promise.all([fetchYouTubeLive(), fetchGitHubQueue(env)]);
        replyHtml = buildDashHtml(yt, gh);
      } else if (lower.startsWith("/status") || lower === "status") {
        const gh = await fetchGitHubQueue(env);
        const runStatus = gh.lastRun ? `${gh.lastRun.status} (${gh.lastRun.conclusion || "running"})` : "unavailable (set GH_TOKEN or check Actions)";
        replyHtml = `🟢 <b>24/7 CLOUD SYSTEM: ONLINE</b>\n` +
          `• <b>Published:</b> <code>${gh.uploaded.length}</code>\n` +
          `• <b>Ready on Deck:</b> <code>${gh.readyOnDeck.length} Shorts</code>\n` +
          `• <b>Last GitHub Action:</b> <code>${esc(runStatus)}</code>`;
      } else if (lower.startsWith("/videos") || lower === "videos") {
        const yt = await fetchYouTubeLive();
        const topList = yt.shorts.slice(0, 15).map((s, i) => `${i + 1}. <a href="https://youtube.com/shorts/${s.id}">${esc(s.title)}</a> — <b>${esc(s.viewsText)}</b>`);
        replyHtml = `🎥 <b>LIVE YOUTUBE SHORTS (${esc(yt.subscribers)} | ${esc(yt.channelTotalViews)})</b>\n` +
          (topList.length ? topList.join("\n") : "No Shorts parsed from YouTube feed yet.");
      } else if (lower.startsWith("/upload") || lower === "upload") {
        replyHtml = await dispatchWorkflow(env, "daily_shorts.yml", "Cloud Upload (YouTube + IG)");
      } else if (lower.startsWith("/sync") || lower === "sync") {
        replyHtml = await dispatchWorkflow(env, "analytics_sync.yml", "Analytics & Growth Sync");
      } else if (lower.startsWith("/stock") || lower === "stock") {
        replyHtml = await dispatchWorkflow(env, "cloud_auto_stock.yml", "B&W Short Factory");
      } else if (lower.startsWith("/longform") || lower === "longform") {
        replyHtml = await dispatchWorkflow(env, "weekly_compilations.yml", "16:9 Narrated Compilation");
      } else if (lower.startsWith("/agents") || lower === "agents") {
        replyHtml = await dispatchWorkflow(env, "agents_pipeline.yml", "7-Agent Crew + Self-Test");
      } else {
        replyHtml = `🤖 <b>StickNation Cloud Assistant</b>\n• /dash — Channel &amp; queue dashboard\n• /videos — Live YouTube Shorts\n• /status — System &amp; cron status\n• /upload — Trigger YouTube + IG upload\n• /sync — Pull Analytics v2 &amp; growth report\n• /stock — Build next B&amp;W Short in cloud\n• /longform — Trigger 16:9 narrated compilation\n• /agents — Run self-test + daily brief`;
      }

      await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: chatId, text: replyHtml.slice(0, 4000), parse_mode: "HTML", disable_web_page_preview: true })
      });
      return new Response("OK", { status: 200 });
    } catch (err) {
      await fetch(`https://api.telegram.org/bot${botToken}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: allowedChatId, text: `⚠️ Bot error: ${err.message}` })
      }).catch(() => {});
      return new Response("Error: " + err.message, { status: 200 });
    }
  }
};
