local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name = "t_scroll_txt",
  properties = {
    
    contents =  "scroll me — this is the contents the scroll class clips. Drag inside the panel and the column moves under the frame while the panel itself stays put. The text is one long string: the layer is 420 px wide, so it wraps into the column you see, and it is deliberately several times taller than the panel so there is somewhere to scroll to. Keep dragging past the bottom and the list stops at the last line; drag back to the top and it stops there too. Touch scrolling, momentum and clipping all come from the plugin's scroll class — the page only supplies this text and the panel around it.",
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
