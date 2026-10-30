-- checked-in layer template for the shared index background (option pair O1).
--
--   kwik layer add bg --layer Photoshop/biscuit_design/templates/shared_bg.lua --pages <nav page>
--
-- Same reasoning as shared_image.lua: `isSharedAsset` is hardcoded false by `layer add --image`
-- (lib/layer_ops.lua:640) and `layer set` cannot write it, and a shared asset lives at
-- assets/images/<name>.png rather than assets/images/<page>/<name>.png.
local M = require("components.kwik.layer_image").new()
local app = require("controller.Application")

local layerProps = {
  blendMode = 'normal',
  height    = 1280,
  width     = 1920,
  kind      = 'pixel',
  name      = "bg",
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
  self.imagePath = "shared/specimen_bg.png"
end

function M:create(UI)
  local sceneGroup = UI.sceneGroup
  self.imagePath = "shared/specimen_bg.png"
  local obj = self:createImage(UI)
  if obj == nil then return end
  local px, py = app.getPosition(layerProps.x, layerProps.y)
  obj.x, obj.y = px, py
  -- the editor re-applies layerProps.mX/mY after create; those were computed at module load,
  -- before the skin settled the content size, so they must be corrected too.
  layerProps.mX, layerProps.mY = px, py
  obj.anchorX = layerProps.anchorX
  obj.anchorY = layerProps.anchorY
  obj.layerIndex = #UI.layers + 1
  UI.layers[obj.layerIndex] = obj
  sceneGroup[obj.name] = obj
  -- The scene list in the generated page file always ends with `{ bg={} }`, so this layer is
  -- created last and paints over every thumbnail, label and hit target (issue #3: 47 layers
  -- rendered as an empty card). `layerAsBg` is not read by the plugin, so send it to the back
  -- explicitly — here and again in didShow, after the editor has re-applied the scene.
  if obj.toBack ~= nil then obj:toBack() end
end

function M:didShow(UI)
  local obj = UI.sceneGroup and UI.sceneGroup[layerProps.name]
  if obj ~= nil and obj.toBack ~= nil then obj:toBack() end
end
function M:didHide(UI) end
function M:destroy(UI) end
function M.getProps() return layerProps end

return M
