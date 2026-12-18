# Alibaba HappyWan (Wan 4) Long Video API SDK & CLI (`happywan-api`)

Minimal, zero-dependency **Python** and **Node.js** CLI/SDK for **Alibaba `happywan` (Wan 4)** — **2–45 second single-pass video generation with free native audio** (`480P` `$0.028/s` · `720P` `$0.056/s` · `1080P` `$0.112/s`, multi-tier failover, `Idempotency-Key` 24h retry safety, automatic `$0` failure refunds).

- **Playable HappyWan (Wan 4) Prompts & Live API Spec Hub:** https://modelpop.dev/prompts/model/happywan
- **Live Pricing & Budget Calculator (`GET /api/pricing`):** https://modelpop.dev/pricing/happywan
- **30-Day Public `$0` Failure Refund Telemetry:** https://modelpop.dev/api/public/reliability

---

## Live Pricing Comparison (`2026-12-18`)

| Resolution | Native Audio | ModelPop AI (`happywan`) | 5s Clip | 15s Clip | 30s Single-Pass | 45s Single-Pass |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`480P`** | Included (`$0`) | **`$0.028/s`** | **`$0.14`** | `$0.42` | `$0.84` | `$1.26` |
| **`720P`** | Included (`$0`) | **`$0.056/s`** | **`$0.28`** | `$0.84` | `$1.68` | `$2.52` |
| **`1080P`** | Included (`$0`) | **`$0.112/s`** | **`$0.56`** | `$1.68` | `$3.36` | `$5.04` |

*(Compare `720P` `$0.056/s` vs `$0.10/s` on Alibaba Cloud International / third-party hosts — **44% lower** with `0%` top-up fee, `$0/month` subscription, and `$5` minimum prepaid USD. Daily open-source tracker: [modelpop-ai/benchmarks](https://github.com/modelpop-ai/benchmarks))*

---

## Hard `happywan` Production Rules (Enforced Pre-Flight)

1. **Duration Range (`2..45` or `-1` Smart Auto):** Use `duration=-1` to let Wan 4 auto-pace the scene, or pick an integer from `2` to `45` seconds.
2. **Public `https://` URLs Required for Frame/Reference Inputs:** `first_frame`, `last_frame`, and `reference_images` must be public `https://` URLs (inline `data:` base64 URIs are rejected pre-flight at `$0` charge).
3. **Draft Cheap at `480P` (`$0.028/s`), Finalize at `720P`/`1080P`:** Test camera beats & audio timing at `$0.14` per 5s clip before rendering final `1080P`.

---

## Quick Start — Python (Zero External Dependencies)

```bash
export MODELPOP_API_KEY="sk-your-key"   # Create at https://modelpop.dev ($5 min prepaid, Card / Apple Pay / Alipay)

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

## Minimal `curl` Example

```bash
curl -sS -X POST https://modelpop.dev/v1/videos \
  -H "Authorization: Bearer $MODELPOP_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: happywan-demo-$(date +%s)" \
  -d '{
    "model": "happywan",
    "prompt": "Single-take 10-second camera glide through a misty bamboo forest at dawn, natural wind and birdsong.",
    "resolution": "480P",
    "duration": 10,
    "ratio": "16:9",
    "audio": true,
    "output_format": "mp4"
  }'
```

---

## Ecosystem Integrations (All MIT Open-Source)

- **Complete HappyWan (Wan 4) Pricing & Engineering Guide:** https://modelpop.dev/blog/how-to-use-happywan-wan-4-video-api-2026
- **HappyWan vs Seedance 2.5 Cost Breakdown:** https://modelpop.dev/blog/happywan-vs-seedance-2-5-video-api-pricing-comparison-2026
- **ComfyUI Custom Nodes (`comfyui-modelpop`):** https://github.com/modelpop-ai/comfyui-modelpop
- **n8n Community Node (`n8n-nodes-modelpop`):** https://github.com/modelpop-ai/n8n-nodes-modelpop
- **Hosted Remote HTTP MCP (`https://modelpop.dev/mcp`):** https://github.com/modelpop-ai/modelpop-mcp-server
- **Agent Skills (`npx skills add modelpop-ai/skills`):** https://github.com/modelpop-ai/skills

## License

MIT
