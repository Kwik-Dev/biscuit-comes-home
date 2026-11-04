local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "legend",
  properties = {
    
    contents =  "views 1..8 in order, 1200 ms per frame · metadata: uniform-sized grid, 4x2 cells of 320x480, no sidecar file",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  16,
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
