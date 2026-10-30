local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "t_scroll_txt",
  properties = {
    
    contents =  "scroll me — this text is the contents the scroll class clips",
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
