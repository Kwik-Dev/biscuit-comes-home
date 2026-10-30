-- checked-in `video_png` class (docs/DESIGN-BOOK-PLAN.md D9, and §8b.4).
--
-- The plugin's bundled default for this class requires `components.kwik.layer_video_png`,
-- which this plugin build does not ship (`layer_video.lua` is the player). The shipped
-- reference book requires `components.kwik.layer_video` too, so that is what this does.
local parent,root, M = newModule(...)
-- the class name ends in _png, and the plugin's layerMod derivation strips only the last
-- `_word` — so `screen_video_png` would resolve `screen_video` (ISSUES #29). Pin it.
M.layerMod = "App.biscuit_design.components.video_png.layers.screen"
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "screen",
  class = "video_png",
  properties = {
    target      = "screen",
    url         = "videos/design_seq",
    prefix      = "img",
    suffix      = "",
    startIndex  = "0001",
    numOfImages = 24,
  },
  actions = { onCompelete = "" },
  layerProps = layerProps
}

return require("components.kwik.layer_video").set(M)
