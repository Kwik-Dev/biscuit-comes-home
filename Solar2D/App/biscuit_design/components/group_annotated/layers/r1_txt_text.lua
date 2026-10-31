local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "r1_txt",
  properties = {
    
    contents =  "R1 asset — one PNG (images/shared/specimen_frame.png) is drawn by all 17 pages",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  18,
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
