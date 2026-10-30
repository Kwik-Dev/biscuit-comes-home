-- checked-in base layer for the `sync` bench (page `sync`). Copied as:
--   kwik layer add sentence --book biscuit_design --pages sync \
--       --layer Photoshop/biscuit_design/layers/sync/sentence.lua@sync
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")

local layerProps = {
  name     = "sentence",
  x        = 960,
  y        = 540,
  -- The sync class lays its words out from this rect's TOP-LEFT and divides by `target.width`
  -- (layer_sync.lua:182). With the design-px convention (width 1400) `obj.width` reports 1400, so
  -- the row started at 480-700 = -220, off the left edge of the page (issue #13). 350 x 75 is the
  -- content-px frame of the plate area, so the words start at 305 and flow right onto the plate.
  -- The rect itself is hidden by the class (`target.isVisible = false`); only its bounds are used.
  width    = 350,
  height   = 75,
  xScale = 0.25,
  yScale = 0.25,
  anchorX = 0.5,
  anchorY = 0.5,
  rotation = 0,

  color    = { 0.0549, 0.0470, 0.0353, 1 },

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
