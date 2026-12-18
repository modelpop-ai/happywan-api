#!/usr/bin/env node
/**
 * Zero-dependency Node.js 18+ SDK & CLI for Alibaba HappyWan (Wan 4, 2-45s) via ModelPop AI.
 */

import fs from 'node:fs'
import crypto from 'node:crypto'

const BASE_URL = (process.env.MODELPOP_BASE_URL || 'https://modelpop.dev').replace(/\/+$/, '')
const RATES = { '480P': 0.028, '720P': 0.056, '1080P': 0.112 }
const DONE = new Set(['completed', 'succeeded', 'success', 'done'])
const FAIL = new Set(['failed', 'fail', 'failure', 'error', 'expired', 'cancelled', 'canceled'])

export function buildHappyWanPayload({
  prompt,
  resolution = '720P',
  duration = 5,
  ratio = '16:9',
  audio = true,
  firstFrame = '',
  lastFrame = '',
  refs = [],
}) {
  if (!prompt || !String(prompt).trim()) throw new Error('Prompt is required.')
  const res = String(resolution).trim().toUpperCase()
  if (!RATES[res]) throw new Error(`happywan supports 480P, 720P, or 1080P (got ${resolution}).`)
  if (!Number.isInteger(duration) || (duration !== -1 && (duration < 2 || duration > 45))) {
    throw new Error(`happywan requires duration=-1 or integer 2..45s (got ${duration}).`)
  }
  for (const url of [firstFrame, lastFrame, ...refs].filter(Boolean)) {
    if (!String(url).toLowerCase().startsWith('https://')) {
      throw new Error(`happywan requires public https:// URLs (got ${String(url).slice(0, 40)}).`)
    }
  }
  const body = {
    model: 'happywan',
    prompt: String(prompt).trim(),
    resolution: res,
    duration,
    seconds: String(duration),
    ratio,
    audio: Boolean(audio),
    output_format: 'mp4',
  }
  if (firstFrame) body.first_frame = firstFrame.trim()
  if (lastFrame) body.last_frame = lastFrame.trim()
  const cleanRefs = refs.map((u) => String(u).trim()).filter(Boolean)
  if (cleanRefs.length) body.reference_images = cleanRefs
  return body
}

function extractVideoUrl(obj) {
  if (!obj || typeof obj !== 'object') return ''
  for (const k of ['url', 'video_url', 'output_url']) {
    if (typeof obj[k] === 'string' && obj[k].startsWith('https://')) return obj[k]
  }
  for (const k of ['video', 'output', 'result', 'data', 'file']) {
    const found = extractVideoUrl(obj[k])
    if (found) return found
  }
  return ''
}

export async function generateHappyWanVideo(opts) {
  const apiKey = (opts.apiKey || process.env.MODELPOP_API_KEY || '').trim()
  if (!apiKey) throw new Error('Set MODELPOP_API_KEY (create one at https://modelpop.dev).')
  const payload = buildHappyWanPayload(opts)
  const idemKey = opts.idempotencyKey || `happywan-${crypto.randomBytes(8).toString('hex')}`

  const res = await fetch(`${BASE_URL}/v1/videos`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${apiKey}`,
      'Content-Type': 'application/json',
      'Idempotency-Key': idemKey,
    },
    body: JSON.stringify(payload),
  })
  const created = await res.json()
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${JSON.stringify(created)}`)

  const taskId = String(created.id || created.task_id || created?.data?.id || '').trim()
  if (!taskId) throw new Error(`Missing task id: ${JSON.stringify(created)}`)

  let state = created
  const deadline = Date.now() + (opts.timeoutMs || 600_000)
  while (Date.now() < deadline) {
    const status = String(state.status || state?.data?.status || '').toLowerCase()
    if (DONE.has(status)) break
    if (FAIL.has(status)) throw new Error(`Task ${taskId} failed (auto $0 refunded): ${JSON.stringify(state)}`)
    await new Promise((r) => setTimeout(r, opts.pollIntervalMs || 8000))
    const poll = await fetch(`${BASE_URL}/v1/videos/${encodeURIComponent(taskId)}`, {
      headers: { Authorization: `Bearer ${apiKey}` },
    })
    state = await poll.json()
  }

  const videoUrl = extractVideoUrl(state) || `${BASE_URL}/v1/videos/${encodeURIComponent(taskId)}/content`
  if (opts.outPath) {
    const dl = await fetch(videoUrl, { headers: { Authorization: `Bearer ${apiKey}` } })
    if (!dl.ok) throw new Error(`Download failed: HTTP ${dl.status}`)
    fs.writeFileSync(opts.outPath, Buffer.from(await dl.arrayBuffer()))
  }

  return {
    task_id: taskId,
    idempotency_key: idemKey,
    video_url: videoUrl,
    saved_to: opts.outPath || null,
    estimated_cost_usd: payload.duration > 0 ? Number((payload.duration * RATES[payload.resolution]).toFixed(4)) : null,
  }
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('happywan.mjs')) {
  const args = process.argv.slice(2)
  const get = (flag, fallback = '') => {
    const idx = args.indexOf(flag)
    return idx >= 0 && args[idx + 1] ? args[idx + 1] : fallback
  }
  const prompt = get('--prompt')
  if (!prompt) {
    console.error('Usage: node happywan.mjs --prompt "..." [--resolution 720P] [--duration 5] [--ratio 16:9] [--out clip.mp4]')
    process.exit(1)
  }
  const result = await generateHappyWanVideo({
    prompt,
    resolution: get('--resolution', '720P'),
    duration: Number(get('--duration', '5')),
    ratio: get('--ratio', '16:9'),
    audio: !args.includes('--no-audio'),
    firstFrame: get('--first-frame', ''),
    lastFrame: get('--last-frame', ''),
    outPath: get('--out', ''),
  })
  console.log(JSON.stringify(result, null, 2))
}
