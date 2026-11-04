# cast/ — reference sheets (§D2)

One PSD per character whose **layers are the views**. The layer set is fixed by
§D2.2 and is also the dataset order:

    face_forward, body_front, face_threequarter, body_threequarter,
    face_profile, body_side, body_back, detail_outfit

Canvas **1280 × 1920** (= 4 × the 320 × 480 portrait design space); every view is
a **full-canvas layer** at `(640, 960)`, so the figure scale and baseline are
identical across views and nothing can be mis-placed.

```bash
python3 Scripts/cast_sheets.py --render            # 8 views per character, existing LoRAs
python3 Scripts/cast_sheets.py --assemble --dataset
```

`--render` uses the character's Cast `subject_ids` (Ellie 15, Biscuit 16, Dad 17)
— no LoRA is trained, and triggers are applied by the backend, never typed.
`--assemble` writes `cast/<character>.layers.yaml` and `cast/<character>.psd`;
`--dataset` exports `datasets/<trigger>/` with PNG + caption pairs whose caption
carries the registered trigger.

Invariants from §D2.3 are enforced in the prompt tail: one outfit, one
hairstyle, one palette, one light direction, one medium, flat neutral backdrop,
no text, no props the character does not own.
