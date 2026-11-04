local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "legend",
  properties = {
    
    contents =  "same frames, rects read from assets/sprites/ellie_views.json (Adobe Animate shape, spriteSourceSize offsets)",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  16,
    alignment =  "center",
    
    color    = { 0, 0, 0, 1 },
    
    orientation = "horizontal",
    scaleX = nil,
    scaleY = nil,
    paddingX = 0,
    paddingY = -2,
    alpha = nil},
  layerProps = layerProps
}
--
return require("components.kwik.layer_text").set(M)
