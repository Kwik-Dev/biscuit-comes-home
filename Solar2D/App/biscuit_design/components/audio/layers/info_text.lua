local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "info",
  properties = {
    
    contents =  "short/design_blip.wav · long/design_ambience.mp3 · channels 1 and 2",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  18,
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
