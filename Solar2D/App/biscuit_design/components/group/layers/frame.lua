-- checked-in base layer for the frame `group` (pages `group`, `group_annotated`).
--
-- The base itself draws nothing: `group` is a *container* class, and page_group.lua builds a
-- display.newGroup from `members`, re-parenting the named scene objects into it
-- (page_group.lua:72-95). The base exists because every class needs a layer to attach to.
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")

local layerProps = {
  name     = "frame",
  x        = 960,
  y        = 640,
  width    = 1920,
  height   = 1280,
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
function M:init(UI)
end
--
function M:create(UI)
  local obj = shape.createRectangle(self.layerProps)
  obj.alpha = 0
  obj.layerIndex = #UI.layers+1
  UI.layers[obj.layerIndex] = obj
  UI.sceneGroup:insert(obj)
  UI.sceneGroup[obj.name] = obj
end

function M:didShow(UI)
end

function M:didHide(UI)
end

function  M:destroy(UI)
end
--
function M:new(props)
  return self:newInstance(props, layerProps)
end
--
return M
