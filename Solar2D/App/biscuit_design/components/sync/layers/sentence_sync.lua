-- checked-in `sync` class for the bench page (docs/DESIGN-BOOK-PLAN.md D9).
--
-- `audioProps` / `textProps` are sibling tables of `properties`, and `layer set` only writes
-- inside `M.properties` (lib/layer_ops.lua:1300-1320), so they cannot travel through the CLI.
-- The values that *are* inside `properties` (wordTouch, langClassDelegate, autoPlay) are set
-- afterwards with `kwik layer set`.
--
-- `langClassDelegate = true` is what makes layer_sync.lua read the timing file
-- (`audioProps.filename` with .mp3 -> .txt) and the per-word clips under
-- `audios/<textProps.sentenceDir>/` (layer_sync.lua:105-125). The plugin default is `false`,
-- which leaves `self.line` nil and falls back to the hardcoded M.line table.
local parent,root, M = newModule(...)

local M = {
  name = "sentence",
  layer = "sentence",
  class = "sync",
  folder = "sync",
  properties = {
    target       = "sentence",
    autoPlay     = true,
    backgroundRectColor = { 0.09, 0.08, 0.06, 1 },
    delay        = 0,
    fadeDuration = 1000,
    langClassDelegate = true,
    speakerIcon  = true,
    speakerIconColor = { 0.78, 0.64, 0.29, 1 },
    wordTouch    = true,
  },
  audioProps = {
    filename = "sync/design_sync.mp3",
    channel  = 2,
    volume   = 10,
  },
  textProps = {
    filename = "sync/design_sync.txt",
    folder   = nil,
    font     = "",
    fontColor   = { 0.95, 0.92, 0.86 },
    fontColorHi = { 0.78, 0.64, 0.29 },
    fontSize    = 34,
    language    = "",
    padding     = 10,
    readDir     = "leftToRight",
    -- readSyncText() validates `App/<book>/assets/audios/<sentenceDir>/<word>.mp3`, so this must
    -- include the `sync/` segment. syncSound.lua then prepends `audioDir.."sync/"` again when it
    -- loads the word (lib/util.lua:284 vs syncSound.lua:89-95) — the two disagree, so the clips are
    -- mirrored into assets/audios/sync/sync/<dir>/ by Scripts/design_build.sh (DESIGN-BOOK-PLAN §8b.15).
    sentenceDir = "sync/design_sync",
  },
  actions = { onComplete = "" },
}

return require("components.kwik.layer_sync").set(M)
