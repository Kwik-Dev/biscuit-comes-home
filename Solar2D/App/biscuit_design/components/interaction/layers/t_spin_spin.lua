local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}

local M = {
  name="t_spin",
  --
  properties = {
    
    target = "t_spin",
    type  = "",
    isActive = "true",
    minAngle  = 0,
    maxAngle  = 0
    
  },
  --
  actions={
  
  },
  --
  layerProps = layerProps
}

function M:create(UI)
  self:setSpin(UI)
end

function M:didShow(UI)
  self:activate(UI)
end

function M:didHide(UI)
  self:deactivate(UI)
end

return require("components.kwik.layer_spin").set(M)