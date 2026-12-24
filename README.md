# Alibaba HappyWan (Wan 4) Long Video API SDK & CLI (`happywan-api`)

Minimal, zero-dependency **Python** and **Node.js** CLI/SDK for **Alibaba `happywan` (Wan 4)** — **2–45 second single-pass video generation with free native audio** (`480P` `$0.028/s` · `720P` `$0.056/s` · `1080P` `$0.112/s`, multi-tier failover, `Idempotency-Key` 24h retry safety, automatic `$0` failure refunds).

- **Playable HappyWan (Wan 4) Prompts & Live API Spec Hub:** https://modelpop.dev/prompts/model/happywan
- **Live Pricing & Budget Calculator (`GET /api/pricing`):** https://modelpop.dev/pricing/happywan
- **30-Day Public `$0` Failure Refund Telemetry:** https://modelpop.dev/api/public/reliability

---

## Live Pricing Comparison (`2026-12-22`)

| Resolution | Native Audio | ModelPop AI (`happywan`) | 5s Clip | 15s Clip | 30s Single-Pass | 45s Single-Pass |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`480P`** | Included (`$0`) | **`$0.028/s`** | **`$0.14`** | `$0.42` | `$0.84` | `$1.26` |
| **`720P`** | Included (`$0`) | **`$0.056/s`** | **`$0.28`** | `$0.84` | `$1.68` | `$2.52` |
| **`1080P`** | Included (`$0`) | **`$0.112/s`** | **`$0.56`** | `$1.68` | `$3.36` | `$5.04` |

*(Compare `720P` `$0.056/s` vs `$0.10/s` on Alibaba Cloud International / third-party hosts — **44% lower** with `0%` top-up fee, `$0/month` subscription, and `$5` minimum prepaid USD via **Waffo Pancake MoR** — Visa, Mastercard, AMEX, Apple Pay, Google Pay, Alipay, WeChat Pay & local wallets. Consumed API credits are strictly non-refundable; remaining unused prepaid balance is refundable within 14 calendar days. Daily open-source tracker: [modelpop-ai/benchmarks](https://github.com/modelpop-ai/benchmarks))*

---

## Copy-Ready `cURL` — 45s Multi-Shot Single-Pass Video (`POST /v1/videos`)

```bash
curl -sS -X POST https://modelpop.dev/v1/videos \
  -H "Authorization: Bearer $MODELPOP_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: happywan-45s-$(date +%s)" \
  -d '{
    "model": "happywan",
    "prompt": "Cinematic 45-second single-pass short film with native audio. [0-12s] Wide tracking shot through a rain-slicked Tokyo alleyway at dusk as a courier walks past glowing ramen lanterns, steady rain and distant street hum. [12-28s] Medium close-up at a red vending machine as she checks a glowing watch and says calmly: \"Package secured, moving to sector four.\" Mechanical click and soft neon buzz. [28-45s] Fast steadicam tracking shot sprinting down a covered arcade toward a sunlit harbour terrace as rain clears, footsteps splashing and ferry horn in the distance.",
    "resolution": "1080P",
    "duration": 45,
    "ratio": "16:9",
    "audio": true,
    "output_format": "mp4"
  }'
```

Poll `GET https://modelpop.dev/v1/videos/<task_id>` every `10s` until `status` is `completed`, then fetch `video_url` (or `GET /v1/videos/<task_id>/content`). Tip: draft first at `"resolution": "480P"` (`$1.26` for 45s) before rendering final `"1080P"` (`$5.04` for 45s).

---

## Hard `happywan` Production Rules (Enforced Pre-Flight)

1. **Duration Range (`2..45` or `-1` Smart Auto):** Use `duration=-1` to let Wan 4 auto-pace the scene, or pick an integer from `2` to `45` seconds.
2. **Public `https://` URLs Required for Frame/Reference Inputs:** `first_frame`, `last_frame`, and `reference_images` must be public `https://` URLs (inline `data:` base64 URIs are rejected pre-flight at `$0` charge).
3. **Draft Cheap at `480P` (`$0.028/s`), Finalize at `720P`/`1080P`:** Test camera beats & audio timing at `$0.14` per 5s clip before rendering final `1080P`.

---

## Quick Start — Python (Zero External Dependencies)

```bash
export MODELPOP_API_KEY="sk-your-key"   # Create at https://modelpop.dev ($5 min prepaid, Card / Apple Pay / Google Pay / Alipay / WeChat Pay)

# 1. Draft a 10-second 480P clip with native audio ($0.28 total)
python happywan.py \
  --prompt "Continuous 10-second steadicam tracking shot following a barista pouring latte art in a sunlit Tokyo cafe, warm morning dust motes, natural espresso machine hiss and soft ceramic clink." \
  --resolution 480P \
  --duration 10 \
  --ratio 16:9 \
  --out cafe_draft.mp4

# 2. Render a 20-second 720P image-to-video scene ($1.12 total)
python happywan.py \
  --prompt "Slow orbital camera sweep around the neon harbor as ferries glide across shimmering reflections." \
  --resolution 720P \
  --duration 20 \
  --first-frame "https://example.com/harbor.jpg" \
  --out harbor_20s.mp4
```

## Quick Start — Node.js 18+ (Zero Dependencies)

```bash
export MODELPOP_API_KEY="sk-your-key"

node happywan.mjs \
  --prompt "Single-take 15-second camera glide through a misty bamboo forest at dawn, gentle wind rustling leaves and distant birdsong." \
  --resolution 720P \
  --duration 15 \
  --ratio 16:9 \
  --out bamboo_15s.mp4
```

## Ecosystem Integrations (All MIT Open-Source)

- **Complete HappyWan (Wan 4) Pricing & Engineering Guide:** https://modelpop.dev/blog/how-to-use-happywan-wan-4-video-api-2026
- **HappyWan vs Seedance 2.5 Cost Breakdown:** https://modelpop.dev/blog/happywan-vs-seedance-2-5-video-api-pricing-comparison-2026
- **Hosted Remote HTTP MCP (`https://modelpop.dev/mcp`, `v1.1.10` · `mcptry 100/100`, `#1` in Design & Creative) & npm Server:** https://github.com/modelpop-ai/modelpop-mcp-server
- **Agent Skills (`npx skills add modelpop-ai/skills`, `v1.2.3`):** https://github.com/modelpop-ai/skills
- **ComfyUI Manager (Official 1-Click Install, `v1.0.3`) & n8n Community Node (`v1.0.6`):** https://github.com/modelpop-ai/comfyui-modelpop · https://github.com/modelpop-ai/n8n-nodes-modelpop
- **Companion Zero-Dependency MIT SDKs:** [`claude-opus-5-6-api`](https://github.com/modelpop-ai/claude-opus-5-6-api) · [`gpt-6-3-astra-api`](https://github.com/modelpop-ai/gpt-6-3-astra-api) · [`seedance-2-6-api`](https://github.com/modelpop-ai/seedance-2-6-api) · [`kling-4-5-api`](https://github.com/modelpop-ai/kling-4-5-api) · [`minimax-h3-api`](https://github.com/modelpop-ai/minimax-h3-api) · [`magi-2-api`](https://github.com/modelpop-ai/magi-2-api) · [`midjourney-rest-api`](https://github.com/modelpop-ai/midjourney-rest-api) · [`nano-banana-3-api`](https://github.com/modelpop-ai/nano-banana-3-api)

## License

MIT
