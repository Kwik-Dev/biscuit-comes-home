-- checked-in layer template for the shared page card (R1 in docs/DESIGN-BOOK-PLAN.md §4).
--
-- Used by Scripts/design_build.sh as:
--   kwik layer add card --layer Photoshop/biscuit_design/templates/shared_image.lua --pages <page>
--
-- Why a template instead of `kwik layer add --image`: the generated image layer hardcodes
-- `isSharedAsset = "false"` (lib/layer_ops.lua:640) and `layer set` cannot write it, because it
-- only writes scalar keys. One PNG serves all pages, so the flag has to travel with the file.
--
-- The consequence, and the reason `init` is overridden: the generated layer prefixes the page
-- name onto the image path (`UI.page .. imageName`). A shared asset lives at
-- assets/images/<name>.png, not assets/images/<page>/<name>.png, so the prefix must not be added.
local M = require("components.kwik.layer_image").new()
local app = require("controller.Application")

local layerProps = {
  blendMode = 'normal',
  height    = 1280,
  width     = 1920,
  kind      = 'pixel',
  name      = "card",
  type      = "png",
  x         = 960,
  y         = 640,
  alpha     = 1,
  anchorX   = 0.5,
  anchorY   = 0.5,
  rotation  = 0,
  shapedWith = "",
}

M.attachToEdge   = ""
M.layerAsBg      = false
M.isSharedAsset  = true

M:setProps(layerProps)

function M:init(UI)
  self.imagePath = "shared/specimen_frame.png"
end

function M:create(UI)
  local sceneGroup = UI.sceneGroup
  self.imagePath = "shared/specimen_frame.png"
  local obj = self:createImage(UI)
  if obj == nil then return end

  local px, py = app.getPosition(layerProps.x, layerProps.y)
  obj.x, obj.y = px, py
  -- the editor re-applies layerProps.mX/mY after create; those were computed at module load,
  -- before the skin settled the content size, so they must be corrected too.
  layerProps.mX, layerProps.mY = px, py
  obj.anchorX = layerProps.anchorX
  obj.anchorY = layerProps.anchorY
  obj.rotation = layerProps.rotation or 0
  obj.shapedWith = layerProps.shapedWith

  obj.layerIndex = #UI.layers + 1
  UI.layers[obj.layerIndex] = obj
  sceneGroup[obj.name] = obj
end

function M:didShow(UI)
end

function M:didHide(UI)
end

function M:destroy(UI)
end

function M.getProps()
  return layerProps
end

return M
