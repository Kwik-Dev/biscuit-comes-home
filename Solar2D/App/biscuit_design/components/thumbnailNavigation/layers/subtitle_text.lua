local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "subtitle",
  properties = {
    
    contents =  "cast · sheets · audio · video · reuse · motion",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  20,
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
