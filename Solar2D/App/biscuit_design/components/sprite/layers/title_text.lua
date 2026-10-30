local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "title",
  properties = {
    
    contents =  "sprite · uniform-sized",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  48,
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
