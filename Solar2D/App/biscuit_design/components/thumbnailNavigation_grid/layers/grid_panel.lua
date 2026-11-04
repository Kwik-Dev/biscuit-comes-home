-- Checked-in layer template: the flat panel behind the baked navigation grid.
--
--   kwik layer add grid_panel --pages thumbnailNavigation_grid --x 960 --y 640 --size 1460x652 \
--        --layer Photoshop/biscuit_design/templates/grid_panel.lua
--
-- The grid's thumbnails are page captures of this same book, so their body is the same beige as
-- `specimen_bg.png` and they vanished into the background (issue #3). One muted sage panel behind
-- the block makes all 15 read, without adding a plate per cell. It is deliberately not black: a
-- near-black slab fights the book's cream/earth palette. Set the alpha to 0 for no fill, but then
-- the beige cells stop separating from the beige page.
-- weight=
--
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")
--
local layerProps = {
  name     = "grid_panel",
  x        = 960,
  y        = 660,
  width    = 1500,
  height    = 820,
  xScale = 0.25,
  yScale = 0.25,
  anchorX = 0.5,
  anchorY = 0.5,
  rotation = 0,
  
  color    = { 0.36, 0.40, 0.32, 1 },   -- muted sage, not black (was 0.16,0.15,0.14)
  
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
  -- the generated scene list does not guarantee insertion order, and the panel landed in front of
  -- the middle row of thumbnails; same fix as shared_bg.lua — send it behind everything.
  if obj.toBack ~= nil then obj:toBack() end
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