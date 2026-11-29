# COST TRACKER & COST REPORT (`$0.00` Strict Operational Lock)

| Service / Tool | Tier Used | Actual Cost | Quota / Limits & Notes |
|---|---|---:|---|
| **GitHub Actions** (`ubuntu-latest`) | Public repo free tier | **$0.00** | Uses `fetch-depth: 1` & `concurrency` groups to minimize checkout bandwidth & runner minutes |
| **GitHub Models** (`openai/gpt-4o-mini`) | `GITHUB_TOKEN` free tier | **$0.00** | Strictly gated by `assert_zero_cost` / `BillingHaltError` in `agents/run_agents.py` |
| **Remotion v4** (`@remotion/cli`) | Individual / `<=3` person team Free License | **$0.00** | Paid Company License applies only to `4+` employee for-profit organizations |
| **EdgeTTS + FFmpeg 9.0.2 + Python 3.12+** | Open-source / free | **$0.00** | Local & CI synthesis/muxing; zero external paid TTS keys |
| **YouTube Data API v3 + Analytics v2** | Google API Free Quota | **$0.00** | Daily quota limit guarded by `YT_DAILY_QUOTA_LIMIT=9000` (`~1,600` insert, `3` per competitor channel) |
| **Google Flow / Vertex Veo** | **Not activated (manual/paid gated)** | **$0.00** | Blocked unless explicitly approved (`$0.05-$0.60+/s`) |
| **Per-Approved / Per-Published Video Cost** | Measured V2.0 run rate | **$0.00** | Cost per approved video: `$0.00`; Cost per published video: `$0.00` |
| **Daily / Monthly Hard Cap** | `STRICT_ZERO_COST=true` | **$0.00** | Any paid endpoint triggers `BillingHaltError` + urgent Telegram alert |
