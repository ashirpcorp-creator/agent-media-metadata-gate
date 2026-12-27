# Agent Media Metadata Gate

A dependency-free, stdin-only guard for AI agents and video pipeline reviewers: check whether two independently verified SDR video stream records agree on explicit metadata **before** accepting a delivery encode. A frame hash can match while interpretation tags differ.

## Quick start

Python 3.10+. No installation, network, provider credentials, or media loading is needed.

```sh
python -I inspect_color_tags.py < examples/match.json
python -I inspect_color_tags.py < examples/hold.json
python -m unittest -q
```

On Windows PowerShell:
```powershell
Get-Content -Raw examples/match.json | python -I inspect_color_tags.py
Get-Content -Raw examples/hold.json | python -I inspect_color_tags.py
```

Expected exits: 0 = `MATCH_SDR_METADATA_ONLY`; 3 = `HOLD` for unknown, inconsistent or out-of-scope tags; 2 = malformed input. The result always has `release_approval: false`.

## Input contract

Provide a JSON object containing exactly `master` and `delivery`, each an independently obtained record of the intended video stream with width, height, sample_aspect_ratio, pix_fmt, color_range, color_space, color_transfer and color_primaries. The checker does not acquire or validate media identity itself. A caller must independently establish asset identity, select the correct stream and preserve the source hashes. Example of one read-only collection command for a known local file:

```sh
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,sample_aspect_ratio,pix_fmt,color_range,color_space,color_transfer,color_primaries -of json INPUT.mp4
```

Use the stream object, not the entire ffprobe wrapper. Do not assume the first stream is correct when there are multiple streams. Preserve original metadata. The tool accepts only a conservative list of common SDR tags and formats; wide-gamut/HDR requires separate review. The sample aspect ratio is normalized as an exact fraction. JSON duplicate keys, oversized input and missing values fail closed.

## What it does not prove

No frame equivalence, native 4K, HDR mastering, rotation, per-frame color consistency, decoding, playback, dialogue, audio, rights or publication readiness. Never re-tag or overwrite a master just to obtain a green status. A change may be intentional and require documented human review. Keep this check separate from the actual render, compare aligned frames, and inspect color-managed playback.

The example probe reports a resolved stream view. An MP4 container's color fields and an H.264 coded stream's color fields are separate sources: agreement in a resolved probe does not establish that both independently agree. Where a delivery profile requires that stronger assertion, check the container and coded stream separately, retain their provenance, and report the resolved-only match as metadata-only until that separate evidence is available. See [FFmpeg H.264 metadata documentation](https://ffmpeg.org/ffmpeg-bitstream-filters.html#h264_005fmetadata) and [MOV/MP4 demuxer implementation](https://ffmpeg.org/doxygen/trunk/mov_8c_source.html).

A silent synthetic encoding experiment demonstrated identical decoded pixel hashes with differing matrix tags and missing source color metadata. The included tests use fictional metadata fixtures, including that kind of mismatch; no user footage or identifying records are included.

## Why this exists

Agents can confuse equal pixel samples with equal display interpretation. This gate makes the narrower metadata claim explicit, supports independently validated receipts, and deliberately cannot release or re-encode anything.

Reference for metadata collection: [FFprobe documentation](https://ffmpeg.org/ffprobe.html). Independently implemented, MIT licensed.
