-- checked-in `text` class for role `title` — option page O3-B (docs/DESIGN-BOOK-PAGES.md §2.3b).
--
-- title: near-black on paper
--
-- Why checked in: `text.color` is a {r,g,b,a} table and `kwik layer set` writes scalars only
-- (lib/layer_ops.lua:990-1006), so the palette cannot travel through the CLI. The build script
-- generates the base+class pair with `layer add --class text` and then replaces the generated
-- class with this file — a deterministic copy from a checked-in source, never a hand edit.
local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "title",
  properties = {
    contents = "themed",
    font =  "native.systemFont",
    fontSize =  56,
    alignment =  "center",
    color    = { 0.17, 0.14, 0.11, 1.0 },
    orientation = "horizontal",
    scaleX = nil,
    scaleY = nil,
    paddingX = 0,
    paddingY = -2,
    alpha = 1
  },
  layerProps = layerProps
}
--
return require("components.kwik.layer_text").set(M)
