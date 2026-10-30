-- checked-in base layer for the `video_png` bench (page `video_png`).
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")

local layerProps = {
  name     = "screen",
  x        = 960,
  y        = 540,
  width    =  960,
  height   =  540,
  xScale = 0.25,
  yScale = 0.25,
  anchorX = 0.5,
  anchorY = 0.5,
  rotation = 0,

  color    = { 0, 0, 0, 1 },

  shapedWith = "new_rectangle",
  imageFile = "",
  imageFolder = ""
}

M.layerProps = layerProps
--
function M:init(UI)
end
--
function M:create(UI)
  local obj = shape.createRectangle(self.layerProps)
  -- the PNG-sequence class draws its frames at layerProps.imageWidth/Height; without them it falls
  -- back to the design-px width (960) and each frame is drawn four times too large.
  self.layerProps.imageWidth  = self.layerProps.width  * 0.25
  self.layerProps.imageHeight = self.layerProps.height * 0.25
  obj.layerIndex = #UI.layers+1
  UI.layers[obj.layerIndex] = obj
  UI.sceneGroup:insert(obj)
  UI.sceneGroup[obj.name] = obj
end

function M:didShow(UI) end
function M:didHide(UI) end
function  M:destroy(UI) end
--
function M:new(props)
  return self:newInstance(props, layerProps)
end
--
return M
