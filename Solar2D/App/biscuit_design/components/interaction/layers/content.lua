-- checked-in base layer for the scroll content group (page `interaction`).
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")

local layerProps = {
  name     = "content",
  x        = 620,
  y        = 780,
  width    =  420,
  height   =  280,
  xScale = 0.25,
  yScale = 0.25,
  anchorX = 0.5,
  anchorY = 0.5,
  rotation = 0,

  color    = { 0, 0, 0, 0 },
  alpha    = 0,

  shapedWith = "new_rectangle",
  imageFile = "",
  imageFolder = ""
}

M.layerProps = layerProps
--
function M:init(UI) end
--
function M:create(UI)
  local obj = shape.createRectangle(self.layerProps)
  obj.alpha = 0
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
