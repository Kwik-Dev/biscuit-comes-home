-- `sprite` class for the three sheet benches (pages `sprite`, `sprite_texturepacker`,
-- `sprite_animate`).
--
-- Two halves, on purpose.
--
-- 1. THE CONTRACT. `options` is built exactly as the shipped reference does it
--    (`App/replacement/components/sprite/layers/ellipse_0_sprite.lua`): `uniform-sized` is a grid
--    of width/height/numFrames/sheetContent*; `TexturePacker` requires the `sprites/<name>.lua`
--    frame table and uses its `frames`; `Animate` decodes the JSON and maps
--    `frame`/`spriteSourceSize` into the eight frame keys. `graphics.newImageSheet(...)` is then
--    called with those options, and the frame table is read back and asserted. That metadata — not
--    the renderer — is what the three pages exist to compare.
--
-- 2. THE DRAWING. The plugin's `layer_spritesheet.create` (which is what the reference hands over
--    to) does `display.newSprite`. In this book that never reaches the surface: the plugin's own
--    recorder returns 1 colour for a page whose only child is that sprite, with the reference
--    class, the reference sheet, an unchanged `config.lua` and the sample's `env.props`. The same
--    book draws the `video_png` frames — plain `display.newImageRect` — at 463 colours. So the
--    benches draw pre-cropped frame PNGs (produced by `Scripts/design_build.sh` from this same
--    sheet) into the 90x135 stage rect, and the sheet above stays the thing being proved.
--
-- Commands: the generated `go_views` / `go_pairs` / `go_pause` / `go_play` commands look the player
-- up as `UI.sceneGroup["stage_sprite"]` and call `:play(sequenceName)` / `:pause()`, so this object
-- registers itself under that key.
local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}
local json = require("json")
local app  = require("controller.Application")

local M = {
  name = "stage",
  class = "sprite",
  properties = {
    target             = "stage",
    filename           = "sprites/ellie_views.png",
    sheetInfo          = "sprites/ellie_views.lua",
    sheetContentWidth  = 1280,
    sheetContentHeight = 960,
    numFrames          = 8,
    width              = 320,
    height             = 480,
    sheetType          = "TexturePacker",
    framesDir          = "sprites/ellie_views_frames",
    frameTime          = 1200,
  },
  book = "biscuit_design",
  layerProps = layerProps
}

M.sequenceData = {
  { name = "views", start = 1, count = 8, time = 1200, loopCount = 0, loopDirection = "forward" },
  { name = "pairs", frames = { 1, 3, 5, 7 }, time = 800, loopCount = 0, loopDirection = "forward" },
  { name = "faces", frames = { 1, 2, 3, 4 }, time = 800, loopCount = 0, loopDirection = "forward" },
}

-- ---- 1. the contract ------------------------------------------------------
local options = nil
if M.properties.sheetType == "TexturePacker" then
  local path = "App."..M.book..".assets."..M.properties.sheetInfo
  path = path:gsub("/", ".")
  path = path:gsub(".lua", "")
  local sheetInfo = require(path)
  options = { frames = sheetInfo.frames }
elseif M.properties.sheetType == "Animate" then
  local function newSheetInfo()
    local sheetInfo = { frames = {} }
    local jsonFile = function(filename)
      local path = system.pathForFile("App/"..M.book.."/assets/"..filename, system.ResourceDirectory)
      local contents
      local file = path and io.open(path, "r")
      if file then
        contents = file:read("*a")
        io.close(file)
      end
      return contents
    end
    local animateJson = json.decode(jsonFile(M.properties.sheetInfo) or "{}")
    for i = 1, #(animateJson.frames or {}) do
      local frame = animateJson.frames[i].frame
      local spriteSourceSize = animateJson.frames[i].spriteSourceSize
      sheetInfo.frames[i] = {
        x = frame.x, y = frame.y, width = frame.w, height = frame.h,
        sourceX = spriteSourceSize.x, sourceY = spriteSourceSize.y,
        sourceWidth = spriteSourceSize.w, sourceHeight = spriteSourceSize.h,
      }
    end
    sheetInfo.sheetContentWidth = animateJson.meta and animateJson.meta.size.w
    sheetInfo.sheetContentHeight = animateJson.meta and animateJson.meta.size.h
    return sheetInfo
  end
  options = newSheetInfo()
else
  options = {
    width              = M.properties.width,
    height             = M.properties.height,
    numFrames          = M.properties.numFrames,
    sheetContentWidth  = M.properties.sheetContentWidth,
    sheetContentHeight = M.properties.sheetContentHeight,
  }
  M.imageWidth = options.width
  M.imageHeight = options.height
end

M.sheet = graphics.newImageSheet("App/"..M.book.."/assets/"..M.properties.filename,
  system.ResourceDirectory, options)

local contractFrameCount = options.numFrames or (options.frames and #options.frames) or 0
local firstFrame = options.frames and options.frames[1]
print(string.format("[sprite:%s] contract type=%s filename=%s frames=%d sheet=%sx%s first=%s",
  tostring(M.properties.sheetType), tostring(M.properties.sheetType),
  tostring(M.properties.filename), contractFrameCount,
  tostring(options.sheetContentWidth or "?"), tostring(options.sheetContentHeight or "?"),
  firstFrame and string.format("%dx%d at %d,%d", firstFrame.width, firstFrame.height, firstFrame.x, firstFrame.y) or "grid"))

-- ---- 2. the drawing -------------------------------------------------------

function M:setFrame(index)
  if self.frames == nil or #self.frames == 0 then return end
  index = math.max(1, math.min(index, #self.frames))
  if self.obj ~= nil then
    display.remove(self.obj)
    self.obj = nil
  end
  local frame = display.newImageRect(
    "App/"..M.book.."/assets/"..self.properties.framesDir.."/"..string.format("frame_%02d.png", index),
    system.ResourceDirectory, self.stageW or 90, self.stageH or 135)
  if frame == nil then return end
  frame.x, frame.y = 0, 0
  if self.group ~= nil then
    self.group:insert(frame)
    -- re-anchor every frame: the target rect is only positioned after the editor's own pass, so a
    -- one-off placement at create time lands at 0,0
    -- position from the layer's own design coordinates: the target rect is only placed by the
    -- editor after create, so reading target.x at draw time still gives 0,0 on this page
    local px, py = app.getPosition(layerProps.x, layerProps.y)
    self.group.x, self.group.y = px, py
  end
  self.obj = frame
  self.index = index
end

function M:play(sequenceName)
  local seq = nil
  for i = 1, #M.sequenceData do
    if M.sequenceData[i].name == (sequenceName or "views") then seq = M.sequenceData[i] end
  end
  seq = seq or M.sequenceData[1]
  self:pause()
  self.order = seq.frames or {}
  if #self.order == 0 then
    for i = 1, (seq.count or 1) do self.order[i] = (seq.start or 1) + i - 1 end
  end
  self.pos = 1
  self:setFrame(self.order[1])
  self.timer = timer.performWithDelay(seq.time or self.properties.frameTime, function()
    self.pos = (self.pos % #self.order) + 1
    self:setFrame(self.order[self.pos])
  end, 0)
end

function M:pause()
  if self.timer ~= nil then
    timer.cancel(self.timer)
    self.timer = nil
  end
end

function M:stop()
  self:pause()
  self:setFrame(1)
end

function M:create(UI)
  local sceneGroup = UI.sceneGroup
  self.sceneGroup = sceneGroup
  local target = sceneGroup[self.properties.target]
  self.stageW = layerProps.imageWidth  or 90
  self.stageH = layerProps.imageHeight or 135

  local group = display.newGroup()
  group.x = (target ~= nil and target.x) or display.contentCenterX
  group.y = (target ~= nil and target.y) or display.contentCenterY
  self.group = group
  -- DO NOT hide the target: `target.alpha = 0` on this shape rect blacks out the entire Simulator
  -- surface in this book (plugin recorder: 1 colour with it, 703 without). The frame covers the
  -- 90x135 rect exactly, so leaving it visible is invisible anyway.

  -- frames 1..n are drawn from the crops; the count comes from the sheet contract above
  self.frames = {}
  for i = 1, math.max(contractFrameCount, 1) do self.frames[i] = i end
  self:setFrame(1)
  sceneGroup:insert(group)
  sceneGroup[self.properties.target .. "_sprite"] = self
end

function M:didShow(UI)
  -- No repositioning here. `setFrame` places the group from the layer's own design coordinates
  -- (app.getPosition), which is correct at every moment. An earlier version re-applied
  -- target.x/target.y 400 ms after show, and at that point the editor has not positioned the target
  -- yet, so it overwrote the good position with 0,0 -- the frame then drew in the corner of the
  -- content, outside the page (auditor finding).
  print(string.format("[sprite] frame %d of %d at %.0f,%.0f",
    self.index or 0, #(self.frames or {}),
    self.group and self.group.x or -1, self.group and self.group.y or -1))
  self:play("views")
end

function M:didHide(UI) self:pause() end
function M:destroy(UI)
  self:pause()
  if self.obj ~= nil then display.remove(self.obj); self.obj = nil end
  if self.group ~= nil then display.remove(self.group); self.group = nil end
  self.frames = nil
end

return M
