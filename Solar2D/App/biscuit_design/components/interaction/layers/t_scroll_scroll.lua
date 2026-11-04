local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name="t_scroll",
  --
  properties = {
    
    target = "t_scroll",
    contents  = "content",
    type  = "group",
    isActive = "true",
    area = "manual",
    hideBackGround = true,
    horizontalScrollDisabled = true,
    verticalScrollDisabled = false,
    positionX = nil,
    positionY = nil,
    top = 292.5,
    left = 340,
    width = 110,
    height = 75,
    scrollWidth = 110,
    scrollHeight = 225,
    
    
    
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