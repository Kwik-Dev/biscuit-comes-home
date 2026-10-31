local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "body",
  properties = {
    
    contents =  "6 s at 30 fps must show exactly two badge turns",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  22,
    alignment =  "center",
    
    color    = { 0.95, 0.92, 0.86, 1 },
    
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
