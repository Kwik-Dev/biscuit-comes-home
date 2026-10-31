local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "hl_sprite_texturepacker",
  properties = {
    
    contents =  "sprite_tp",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  26,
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
