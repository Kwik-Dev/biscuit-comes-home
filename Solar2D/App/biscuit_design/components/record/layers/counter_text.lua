local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "counter",
  properties = {
    
    contents =  "6 s = 2 turns",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  24,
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
