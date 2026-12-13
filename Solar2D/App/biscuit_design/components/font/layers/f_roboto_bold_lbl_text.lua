local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}
local M = {
  name = "f_roboto_bold_lbl",
  properties = {
    
    contents =  "Roboto Bold · Apache-2.0",
    font =  "native.systemFont", -- "HiraMaruProN-W4",
    fontSize =  16,
    alignment =  "center",
    
    color    = { 0, 0, 0, 1 },
    
    orientation = "horizontal",
    scaleX = nil,
    scaleY = nil,
    paddingX = 0,
    paddingY = -2,
    alpha = nil},
  layerProps = layerProps
}
--
local baseText = require("components.kwik.layer_text").set(M)
local originalShow = baseText.didShow
function baseText:didShow(UI)
  if originalShow then originalShow(UI) end
  local obj = UI.sceneGroup and (UI.sceneGroup[self.name] or UI.sceneGroup[self.properties and self.properties.target])
  if obj ~= nil then
    obj.isHitTestable = false     -- a caption must not swallow the tap of the button under it
  end
end
return baseText
