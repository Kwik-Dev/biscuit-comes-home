-- checked-in base layer for the sprite benches (pages `sprite`, `sprite_texturepacker`,
-- `sprite_animate`). Copied by Scripts/design_build.sh as:
--
--   kwik layer add stage --book biscuit_design --pages <page> \
--       --layer Photoshop/biscuit_design/layers/sprite/stage.lua@sprite
--
-- It is the sprite's **target**: layer_spritesheet.lua takes its position and, through
-- layerProps.imageWidth/Height (set by layer_image.setProps to width*0.25), the display size.
-- 400 x 600 PSD px therefore renders the 320 x 480 frame at 100 x 150 design px.
local parent,root, M = newModule(...)
local util = require("lib.util")
local app = require "controller.Application"
local shape = require("components.kwik.layer_shape")
--
local layerProps = {
  name     = "stage",
  x        = 620,
  y        = 560,
  width    =  360,
  height   =  540,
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
  local layerProps = self.layerProps
  -- The sprite class shares THIS layerProps table (stage_sprite.lua requires it via M.layerMod)
  -- and layer_spritesheet.lua sizes the sprite from layerProps.imageWidth/Height. Neither mX/mY
  -- nor imageWidth/Height were set, so the editor re-applied a nil position and the sprite sat at
  -- 0,0 at its natural sheet size (204x162 for the probe sheet, 320x480 for ours) while the page
  -- stayed correctly laid out -- with BOTH our sheet and the reference uma sheet. Write both back
  -- from getPosition so the editor has real numbers to re-apply.
  local px, py = app.getPosition(layerProps.x, layerProps.y)
  layerProps.mX, layerProps.mY = px, py
  layerProps.imageWidth  = layerProps.width  * 0.25
  layerProps.imageHeight = layerProps.height * 0.25
  local obj = shape.createRectangle(layerProps)
  --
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
