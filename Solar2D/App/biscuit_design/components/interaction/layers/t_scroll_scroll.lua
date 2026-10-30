local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name="t_scroll",
  --
  properties = {
    
    target = "t_scroll_txt",
    contents  = "content",
    type  = "group",
    isActive = "true",
    area = "layer",
    hideBackGround = true,
    horizontalScrollDisabled = true,
    verticalScrollDisabled = false,
    positionX = nil,
    positionY = nil,
    
    
    
  },
  --
  actions={},
  --
  layerProps = layerProps
}

function M:create(UI)
end

function M:didShow(UI)
  self:setScroll(UI)
end

function M:didHide(UI)
end

return require("components.kwik.layer_scroll").set(M)