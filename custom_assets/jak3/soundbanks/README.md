# Temple pole shutdown sound

To enable the optional Temple pole shutdown cue, run from the repository root:

```powershell
python scripts/build_temple_shutdown_bank.py
```

This generates `TEMPLE3.SBK` from the locally extracted Temple 3 and Sewer 3
banks in `iso_data/jak3/SBK`. The GOAL build copies the generated bank into the
output ISO. Fresh builds use the stock Temple 3 bank by default. Regenerate it after replacing the extracted source banks.

The generator preserves Temple 3's existing sounds, samples, names and userdata.
It adds the native `ELEC_GATE_OFF` sequence, including its tones, LFO, control
grains and three referenced ADPCM samples. No extra soundbank is loaded at runtime.
The generated copyrighted bank is ignored by Git; distribute neither source banks
nor the generated bank in source commits.

Hero Mode plays the cue once when pole 13 reaches its top, when pole 19 unlocks
pole 18, and when pole 18 unlocks pole 17. Ordinary timed electrical cooldowns
do not play it. Existing puzzle resets rearm the respective one-shot latches.

Runtime checks: hear each of the three unlocks once; verify no cue during timed
cooldowns; reset/reenter the puzzle and verify the cue rearms; check Normal Mode
and existing Temple sounds. Compilation and bank structure checks do not verify
audible playback.
