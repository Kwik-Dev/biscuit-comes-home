-- Asset registry for the `biscuit_design` book.
--
-- Maintained by hand *on purpose*: `kwik asset sync` cannot write this file in the
-- installed CLI (it renders the model, then re-validates its own output with
-- `loadstring`, which fails for a non-empty table — `lib/asset.lua:878-885` vs the
-- `loadfile` path `asset check` uses at `lib/asset.lua:65-80`). `kwik asset check`
-- reads this file with the working parser and is the gate, so the registry is
-- validated on every build even though the writer is broken.
--
-- Shape and ordering follow the shipped reference book
-- (`kwik5-CLI/test/reference-books/Solar2D/App/asset/assets/model.lua`): one entry per
-- asset, `links` naming the page/layer that uses it.
local M = {
  audios = {
    {
      name = "design_blip.wav",
      path = "audios/short",
      links = {
        { page = "audio" },
      },
    },
    {
      name = "design_ambience.mp3",
      path = "audios/long",
      links = {
        { page = "audio" },
      },
    },
  },
  syncs = {
    {
      name = "design_sync.mp3",
      path = "audios/sync",
      links = {
        { page = "sync", layers = { "sentence" } },
      },
    },
  },
  videos = {
    {
      name = "design_slate.mp4",
      path = "videos",
      links = {
        { page = "video", layers = { "screen" } },
      },
    },
    {
      name = "design_seq",
      path = "videos/design_seq",
      links = {
        { page = "video_png", layers = { "screen" } },
      },
    },
  },
  -- The sheet PNG is no longer referenced by a class: `display.newSprite` cannot composite on this
  -- build (§8b.16), so the three sheet pages draw pre-sliced frames produced from the same rects
  -- (`design_sheets.py --frames`), registered below.
  sprites = {
    {
      name = "ellie_views.png",
      path = "sprites",
      sheetInfo = "sprites/ellie_views.lua",
      links = {
        { page = "sprite", layers = { "stage" } },
        { page = "sprite_texturepacker", layers = { "stage" } },
        { page = "sprite_animate", layers = { "stage" } },
      },
    },
  },
  particles = {},
  www = {},
  images = {
    {
      name = "specimen_frame.png",
      path = "images/shared",
      links = {},
    },
    {
      name = "specimen_bg.png",
      path = "images/shared",
      links = {},
    },
    {
      name = "ellie.png",
      path = "images/image",
      links = {
        { page = "image", layers = { "ellie" } },
      },
    },
    {
      name = "biscuit.png",
      path = "images/image",
      links = {
        { page = "image", layers = { "biscuit" } },
      },
    },
    {
      name = "dad.png",
      path = "images/image",
      links = {
        { page = "image", layers = { "dad" } },
      },
    },
  },
  thumbnails = {},
  fonts = {},
}
return M
