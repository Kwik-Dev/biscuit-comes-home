-- $weight=
--
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")
--
local layerProps = {
  name     = "t_flash",
  x        = 960,
  y        = 300,
  width    =  150,
  height    =  150,
  xScale = 0.25,
  yScale = 0.25,
  anchorX = 0.5,
  anchorY = 0.5,
  rotation = 0,
  
  color    = { 0.7843137254901961, 0.6352941176470588, 0.2901960784313726, 1 },
  
  shapedWith = "new_rectangle",
  imageFile = "",
  imageFolder = ""
}

M.layerProps = layerProps
--
function M:init(UI)
  --local sceneGroup = UI.sceneGroup
end
--
function M:create(UI)
  local layerProps = self.layerProps
  -- NOTE: layerProps.x/y are PAGE/DESIGN coords (scale-invariant).
  -- app.getPosition() is called inside shape.createRectangle to convert to
  -- sceneGroup-local coords. Do NOT call it here.
  -- local x, y = app.getCenter(layerProps.x, layerProps.y)
  local obj = shape.createRectangle(layerProps)
  --
  obj.layerIndex = #UI.layers+1
  UI.layers[obj.layerIndex] = obj
  UI.sceneGroup:insert(obj)
  UI.sceneGroup[obj.name] = obj
  obj.isHitTestable = true      -- transparent fill alone does not hit-test on this build

end
--
function M:didShow(UI)
end
--
function M:didHide(UI)
end
--
function  M:destroy(UI)
end
--
function M:new(props)
  return self:newInstance(props, layerProps)
end
--
return M