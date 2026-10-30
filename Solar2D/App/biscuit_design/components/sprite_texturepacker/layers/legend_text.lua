local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "legend",
  properties = {
    
    contents =  "same frames, rects read from assets/sprites/ellie_views.lua · delete that file and --frames cannot crop, which is the test",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  16,
    alignment =  "center",
    
    color    = { 0, 1, 1, 1 },
    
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
