# DryStock hackathon film

Separate Remotion/React/TypeScript project. No application imports, AWS calls, live capture, workload computation or external voice service. Only saved curated JSON and a visually inspected historical local product screenshot are used.

```powershell
rtk proxy npm.cmd install --no-audit --no-fund
rtk proxy python scripts/prepare.py
rtk proxy npm.cmd run typecheck
rtk proxy npm.cmd run preview:render
rtk proxy npm.cmd run render
rtk proxy node scripts/normalize.mjs
rtk proxy npm.cmd run verify
rtk proxy node scripts/check-source.mjs
rtk proxy node scripts/qa.mjs final
rtk proxy python scripts/qa-contact.py
rtk proxy node scripts/playback.mjs
```

The approved timeline is 1920×1080, 30 fps, 5,250 frames / 175 seconds. `src/config.ts` centralizes timing, palette, typography, animation and evidence-backed metrics. `src/Film.tsx` implements seven scenes and reusable diagram, record, bar, status, caption and transition components. `scripts/prepare.py` creates the timed approved narration script and SRT without executing the application.

## Narration

Classic Windows David/Zira were available, but no suitable local neural TTS engine/model was found. They were not used to force robotic narration. The complete captioned video is named **DryStock_Visual_Master_Pending_Narration.mp4** and has no claimed narration. No music was added.

To add an owner-recorded track, place it at `public/audio/narration.wav` and create `audio-props.json` containing:

```json
{"audioSrc":"audio/narration.wav"}
```

Record to `output/DryStock_Narration_Script.md` and its timestamps, with a 175-second track. Re-render using the same scene source; configured narration changes the output name to `DryStock_Final_AWS_Demo.mp4` and enables AAC encoding. Recheck duration and sync before publication. No audio asset or props file is required for the pending-narration master.

## Boundaries and outputs

Generated media, QA frames, local product copies, caches and dependencies are ignored by `video/.gitignore`. The small evidence copies are saved source inputs with hashes in ignored `output/evidence-provenance.json`. The original curated files remain unchanged. The screenshot is explicitly labeled local/fictional and is not presented as AWS footage. AWS results are a labeled replay of saved responses; route IDs are abbreviated.

72.03% applies to modeled whole-workflow writes; 95% applies only to modeled GET counter writes, with read units unchanged. Hydration/call/read/latency trade-offs remain visible. Local initialization results are not AWS cold-start reliability or bill savings.

The existing local Chrome binary is used; set `DRYSTOCK_VIDEO_BROWSER` to another approved local browser path if needed. FFmpeg/FFprobe come from the pinned free local Remotion compositor dependency. No source/evidence is uploaded by the rendering scripts. Publication and Git commit/push remain unapproved.
