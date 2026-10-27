# Guaardvark CLI — real commands from this project

Guaardvark is the local AI backend: Cast subjects and LoRA training, image generation, plugins, upscaling, and a raw API passthrough. 115 operational calls were made; these are the ones worth keeping.

Every block below is a command that was actually executed in this project, with the output it actually produced (ANSI stripped, long output truncated). Paths are as they were at the time.

Shell aliases used in the sessions: `$K` = `kwik5-CLI/kwik`, `$G` = `~/.local/bin/guaardvark`, and the backend is always `-s http://localhost:5055`.

---

### Health and status — `guaardvark health`, `guaardvark status`

The first call in every session: is the backend up, which version, is the index loaded, are the Celery workers alive.

```console
$ guaardvark health 2>&1 | head -20; echo "=== status ==="; guaardvark status 2>&1 | head -40
{
  "status": "success",
  "data": {
    "boot_id": "b922c568e3ac468e8fa9f8f88f03ecc1",
    "disk_version": "3.0.1",
    "index_loaded": true,
    "restart_reason": null,
    "restart_required": false,
    "status": "ok",
    "update": null,
    "uptime_seconds": 242406.12,
    "version": "3.0.1"
  }
}
=== status ===
{
… (truncated)
```

### Plugins — `guaardvark plugins list`

Every render and every training run is gated by plugin state (`comfyui`, `upscaling`, `lora_trainer`). `--json` piped through a filter is the usual form.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && timeout 60 guaardvark plugins list 2>&1 | head -30
{
  "status": "success",
  "data": {
    "plugins": [
      {
        "category": "orchestration",
        "config": {
          "auto_merge": false,
          "default_auto_start": false,
          "default_enabled": false,
          "fallback_enabled": false,
          "flight_mode": false,
… (truncated)
```

### Enable a plugin — `guaardvark plugins enable`

Kept because it is instructive: `--yes` is not a valid option on this verb — it fails loudly instead of half-applying the change. Drop the flag and the same call returns `{message: Plugin enabled}`.

```console
$ cd /tmp && ~/.local/bin/guaardvark -s http://localhost:5055 plugins enable lora_trainer --yes 2>&1 | head -20; echo "=== status"; ~/.local/bin/guaardvark -s http://localhost:5055 plugins list 2>&1 | python3 -c '
import sys,json
for p in json.load(sys.stdin)["data"]["plugins"]:
    if p["id"]=="lora_trainer": print(p["id"], p["status"], p["running"], p.get("config",{}).get("default_backend"))'
Usage: guaardvark plugins enable [OPTIONS] PLUGIN_ID
Try 'guaardvark plugins enable --help' for help.
╭─ Error ──────────────────────────────────────────────────────────────────────╮
│ No such option: --yes                                                        │
╰──────────────────────────────────────────────────────────────────────────────╯
=== status
lora_trainer disabled False auto
```

### Start / stop a plugin — `guaardvark plugins start`

`comfyui` is started for renders and stopped when the GPU is needed for training.

```console
$ sleep 8; ~/.local/bin/guaardvark -s http://localhost:5055 plugins start comfyui 2>&1 | head -5; sleep 20; curl -s -m 5 http://localhost:8188/system_stats | python3 -c 'import sys,json;d=json.load(sys.stdin)["system"];print("comfy up, free GB:", round(d["ram_free"]/1e9,1))'
{
  "status": "success",
  "data": {
    "message": "Plugin started successfully",
    "output": "Starting ComfyUI...\nDir: /Users/ymmtny/GitHub/guaardvark/plugins/comfyui/ComfyUI\nPort: 8188\nPython: /Users/ymmtny/GitHub/guaardvark/backend/venv/bin/python\nLog: /Users/ymmtny/GitHub/guaardvark/logs/comfyui.log\nAttention: pytorch (default)\nReserve VRAM: 1.0 GB (default)\nCast LoRAs: /Users/ymmtny/GitHub/guaardvark/data/training/loras\nComfyUI started (PID: 42433)\n",

comfy up, free GB: 35.1
```

### Cast: list, show, plan — `guaardvark cast …`

`cast list` finds the subject ids (15 Ellie, 16 Biscuit, 17 Dad, 18 Farmhouse), `cast show <id>` dumps the bible and training settings, `cast plan <id>` runs the Casting Director.

```console
$ cd /tmp && ~/.local/bin/guaardvark -s http://localhost:5055 cast show 15 2>&1 | python3 -c '
import sys,json
d=json.load(sys.stdin)["data"]
s=d.get("subject",d)
print("bible:", (s.get("bible") or "")[:400])
print("trigger:", s.get("trigger_word"), "status:", s.get("training_status"))
smp=d.get("samples") or []
print("samples:", len(smp))
for x in smp[:5]: print(" ", x.get("id"), x.get("angle"), x.get("image_path") or x.get("path"))'
bible: A six-year-old girl named ellie_v1 with a round, youthful face, soft peach skin texture, and a dusting of light freckles across the bridge of her button nose and high cheekbones. She has large, expressive deep brown eyes framed by thick, dark lashes and soft, slightly arched eyebrows. Her long, wavy golden-blonde hair reaches her mid-back, featuring a small white daisy tucked behind her left ear. 
trigger: ellie_v1 status: untrained
samples: 0
```

### Cast: train a LoRA — `guaardvark cast train`

One subject at a time, base `zimage-turbo`. The 480-step local run takes ~31 minutes.

```console
$ cd /tmp && ~/.local/bin/guaardvark -s http://localhost:5055 cast train 15 --yes --backend local 2>&1 | head -25
{
  "status": "success",
  "data": {
    "base_model_id": "zimage-turbo",
    "job_id": "training_3f1bb282",
    "subject_id": 15,
    "task_id": "9cac697c-884e-4144-a527-cf60dba4568e"
  }
}
```

### Generate art — `guaardvark images generate`

The prompt plus `--subject-ids` is the whole art contract: identity comes from the Cast LoRA, never from a trigger word in the prompt.

```console
$ cd /tmp/anchors && ~/.local/bin/guaardvark -s http://localhost:5055 images generate -f ellie.txt -m zimage-turbo -W 768 -H 768 --style artistic 2>&1 | python3 -c '
import sys,json
d=json.load(sys.stdin)
print(d.get("data",{}).get("batch_id") or d)'
ImageBatch_10-23-2026_034449_014
```

### Poll a render batch — `guaardvark images status`

Batch ids look like `ImageBatch_10-26-2026_021342_030`; the agent polled these instead of sleeping blindly.

```console
$ sleep 25; ~/.local/bin/guaardvark -s http://localhost:5055 images status ImageBatch_10-23-2026_034449_014 2>&1 | python3 -c 'import sys,json;d=json.load(sys.stdin)["data"];print(d["status"],d["completed_images"],"/",d["total_images"],d.get("gpu_wait_reason"))'
running 1 / 8 None
```

### Escape hatch — `guaardvark api request`

For anything the CLI has no verb for: raw REST with the same auth and base URL.

```console
$ ~/.local/bin/guaardvark -s http://localhost:5055 api request GET /api/batch-image/list 2>&1 | head -c 1200
{
  "data": {
    "batches": [
      {
        "batch_id": "ImageBatch_10-23-2026_034810_016",
        "can_retry": true,
        "completed_images": 0,
        "display_name": "a round, friendly farmer in his late fifties with a big bushy grey-brown mustach",
        "end_time": "2026-10-23T04:09:22.816244",
        "failed_images": 2,
… (truncated)
```

### Discover routes — `guaardvark api routes`

How the batch-image and cast-library endpoints were found before using them.

```console
$ cd /tmp && ~/.local/bin/guaardvark images generate --help 2>&1 | grep -iE "subject|cast|lora|seed" | head -10; echo "=== routes"; ~/.local/bin/guaardvark -s http://localhost:5055 api routes 2>/dev/null | grep -iE "generate|batch-image" | head -10
=== routes
    "rule": "/api/bulk-generate/csv-proven"
    "rule": "/api/bulk-generate/csv"
    "rule": "/api/bulk-generate/csv-original"
    "rule": "/api/bulk-generate/demo"
    "rule": "/api/bulk-generate/estimate"
    "rule": "/api/bulk-generate/status"
    "rule": "/api/bulk-generate/status/<job_id>"
    "rule": "/api/bulk-generate/topics/generate"
    "rule": "/api/bulk-generate/retry"
… (truncated)
```

### Upscale — `guaardvark upscale image` / `status`

Used during the bleed investigation. On this box the service is CPU-only, so these jobs never completed a full plate.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && timeout 120 guaardvark upscale status 9c3be0a0eb4e 2>&1 | head -25
{
  "status": "success",
  "data": {
    "completed_at": null,
    "created_at": 1793014364.212697,
    "denoise_strength": 0.0,
    "double_fps": false,
    "error": null,
    "eta_seconds": null,
    "face_enhance": false,
    "fps": 0.0,
    "frames_done": 0,
… (truncated)
```

### Download an upscale model — `guaardvark upscale model-download`

`RealESRGAN_x4plus` (67 MB) and `HAT-L_SRx4` (166 MB) both landed under `plugins/upscaling/models/`.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && timeout 120 guaardvark plugins stop upscaling 2>&1 | tail -4; sleep 2; timeout 300 guaardvark upscale model-download RealESRGAN_x4plus --json 2>&1 | tail -6
    "output": "Stopping Upscaling Service (PID: 98597)...\nUpscaling Service stopped successfully\n",
    "success": true
  }
}

  "status": "error",
  "error": {
    "code": "API_ERROR",
… (truncated)
```

### Jobs and GPU — `guaardvark jobs list`, `guaardvark gpu status`

What is queued, and whether the card is free before starting another render.

```console
$ sleep 28; ~/.local/bin/guaardvark -s http://localhost:5055 jobs list 2>&1 | python3 -c '
import sys,json
for j in (json.load(sys.stdin)["data"].get("jobs") or []): print(j.get("id"),"|",j.get("status"),"|",j.get("progress"),"|",(j.get("description") or "")[:70])'
ImageBatch_10-23-2026_034803_015 | processing | 87 | Generated image 7/8: A full body, front view of a fluffy light-golden 
```

### Start the stack — `guaardvark start`

Also kept as an error example: `--full` does not exist in this build.

```console
$ cd /Users/ymmtny/GitHub/guaardvark && ~/.local/bin/guaardvark start --full 2>&1 | tail -30
Usage: guaardvark start [OPTIONS]
Try 'guaardvark start --help' for help.
╭─ Error ──────────────────────────────────────────────────────────────────────╮
│ No such option: --full                                                       │
╰──────────────────────────────────────────────────────────────────────────────╯
```

---

Base URL is `http://localhost:5055` on macOS. `--json` makes any verb machine-readable;
`api request` covers what the CLI does not wrap. Training and generation are gated by GPU/plugin state, so
`health`, `plugins list` and `gpu status` are the usual first three calls.
