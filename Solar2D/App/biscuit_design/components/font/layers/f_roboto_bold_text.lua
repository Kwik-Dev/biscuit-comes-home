local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}
local M = {
  name = "f_roboto_bold",
  properties = {
    
    contents =  "Biscuit comes home",
    font =  "fonts/Roboto-Bold", -- "HiraMaruProN-W4",
    fontSize =  40,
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
