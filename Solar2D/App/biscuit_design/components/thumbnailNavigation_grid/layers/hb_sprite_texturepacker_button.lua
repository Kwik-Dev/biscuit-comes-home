local parent,root, M = newModule(...)

local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name ="hb_sprite_texturepacker_button",
  properties = {
    
    target = "hb_sprite_texturepacker",
    type  = "",
    eventType = "tap",  -- tap, touch
    over = "",
    btaps = 1,
    mask = "",
   
  },
  actions={
  
    onTap = "go_sprite_texturepacker"
  
  },

    -- buyProductHide =nil
    -- product       =nil
    -- TV =nil
  layerProps = layerProps
}

function M:create(UI)
  local sceneGroup = UI.sceneGroup
  local obj =  self:createButton(UI)
  UI.layers[self.properties.target] = obj
  sceneGroup[self.properties.target] = obj
  sceneGroup:insert(obj)
  self.obj = obj

end

function M:didShow(UI)
  -- for debug
  -- function self.obj:tap(event)
  --   print("tap")
  -- end
 self:addEventListener(UI)
end

function M:didHide(UI)
  self:removeEventListener(UI)
end

return require("components.kwik.layer_button").set(M)