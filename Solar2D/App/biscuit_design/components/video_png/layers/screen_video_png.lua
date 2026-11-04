-- checked-in `video_png` class (docs/DESIGN-BOOK-PLAN.md D9, §8b.4).
--
-- Why this is project code and not a plugin class: this plugin build ships neither
-- `components.kwik.layer_video_png` nor `movieclip_player`, so the class that the exporter
-- generates for a numbered-PNG sequence cannot be satisfied by the plugin at all. The previous
-- version of this file delegated to `layer_video` (the mp4 player), which:
--
--   * plays `videos/design_seq` as if it were a movie file, i.e. draws nothing, and
--   * crashes in a production run, `layer_video.lua:6: attempt to get length of field
--     'singleNames' (a nil value)` — that field is read by `isSingleton`, which the editor path
--     skips and the production path does not.
--
-- So the sequence player lives here: 24 numbered PNGs, a plain display group, and a timer.
-- Nothing in the plugin or `custom/` is touched.
local parent,root, M = newModule(...)
-- the class name ends in _png, and the plugin's layerMod derivation strips only the last
-- `_word` — so `screen_video_png` would resolve `screen_video` (ISSUES #29). Pin it.
M.layerMod = "App.biscuit_design.components.video_png.layers.screen"
local layerProps = require(M.layerMod).layerProps or {}

local BOOK = "biscuit_design"
local FRAME_MS = 1000 / 12      -- 12 fps: 24 frames = 2 s, the same length as design_media.py

local M = {
  name = "screen",
  class = "video_png",
  properties = {
    target      = "screen",
    url         = "videos/design_seq",
    prefix      = "img",
    suffix      = "",
    startIndex  = "0001",
    numOfImages = 24,
    autoPlay    = true,
    loop        = true,
  },
  actions = { onCompelete = "" },
  layerProps = layerProps
}

-- read by the plugin's layer_video.isSingleton(); harmless here and required if this class is
-- ever routed through that module again.
M.singleNames = {"PagePrevM", "PageNextM"}

-- ---- frame player ---------------------------------------------------------

function M:show(index)
  local frames = self.frames
  if frames == nil then return end
  for i = 1, #frames do
    frames[i].isVisible = (i == index)
  end
  self.index = index
end

function M:play()
  if self.frames == nil then return end
  if self.timer == nil then
    self.timer = timer.performWithDelay(FRAME_MS, function()
      local nextFrame = (self.index % #self.frames) + 1
      self:show(nextFrame)
    end, 0)                                  -- 0 = repeat forever
  end
end

function M:pause()
  if self.timer ~= nil then
    timer.cancel(self.timer)
    self.timer = nil
  end
end

function M:stop()
  self:pause()
  self:show(1)
end

-- ---- layer lifecycle ------------------------------------------------------

function M:init(UI) end

function M:create(UI)
  local sceneGroup = UI.sceneGroup
  local props = self.properties
  local target = sceneGroup[props.target]

  local group = display.newGroup()
  group.x = (target ~= nil and target.x) or display.contentCenterX
  group.y = (target ~= nil and target.y) or display.contentCenterY
  local w = layerProps.imageWidth or (target ~= nil and target.width) or 240
  local h = layerProps.imageHeight or (target ~= nil and target.height) or 135

  local dir = "App/" .. BOOK .. "/assets/" .. props.url .. "/"
  self.frames = {}
  for i = 1, props.numOfImages do
    local name = dir .. props.prefix .. string.format("%04d", i) .. (props.suffix or "") .. ".png"
    local ok, frame = pcall(display.newImageRect, group, name, system.ResourceDirectory, w, h)
    if not ok or frame == nil then
      print("[video_png] frame missing:", name)
      frame = display.newRect(group, 0, 0, w, h)
      frame:setFillColor(0, 0, 0)
    end
    frame.isVisible = false
    self.frames[i] = frame
  end
  self.index = 1
  self.frames[1].isVisible = true

  if target ~= nil then
    target.alpha = 0                 -- the rect is the frame box, not artwork
  end

  sceneGroup:insert(group)
  sceneGroup[props.target .. "_png"] = group
  if UI.videos ~= nil then
    UI.videos[props.target] = self
  end
  self.group = group
end

function M:didShow(UI)
  if self.properties.autoPlay ~= false then
    self:play()
  end
end

function M:didHide(UI)
  self:pause()
end

function M:destroy(UI)
  self:pause()
  if self.group ~= nil then
    display.remove(self.group)
    self.group = nil
  end
  self.frames = nil
end

function M.set(instance)
  return setmetatable(instance, { __index = M })
end

return M
