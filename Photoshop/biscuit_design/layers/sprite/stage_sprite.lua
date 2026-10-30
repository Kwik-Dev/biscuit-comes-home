-- `sprite` class for the three sheet benches (pages `sprite`, `sprite_texturepacker`,
-- `sprite_animate`). Checked in because `sequenceData` and the sheet construction are tables /
-- code, and `kwik layer set` only writes scalars (DESIGN-BOOK-PLAN.md D9).
--
-- This file is the *runtime half* the exporter normally renders from
-- `resources/template/components/pageX/replacement/layer_sprite.lua`: that template is what builds
-- `graphics.newImageSheet`, and a hand-written class without it leaves `self.sheet` nil
-- ("Error sheet is emptry" — layer_spritesheet.lua:12). It builds all three contracts from
-- `properties.sheetType`, because that is exactly the difference the three pages compare:
--
--   uniform-sized  a grid: width/height/numFrames/sheetContent*
--   TexturePacker  per-frame rectangles from assets/sprites/<name>.lua
--   Animate        Adobe Animate JSON from assets/sprites/<name>.json
--
-- `book` is hardcoded: the runtime resolves images as `App/<book>/assets/<filename>`.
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
    sheetType          = "uniform-sized",
  },
  book = "biscuit_design",
  layerProps = layerProps
}

-- 8 cast views at 1200 ms each, plus the two reduced sequences the pages use.
M.sequenceData = {
  {
    name = "views",
    start = 1,
    count = 8,
    time = 1200,
    loopCount = 0,
    loopDirection = "forward",
  },
  {
    name = "pairs",
    frames = { 1, 3, 5, 7 },
    time = 800,
    loopCount = 0,
    loopDirection = "forward",
  },
  {
    name = "faces",
    frames = { 1, 2, 3, 4 },
    time = 800,
    loopCount = 0,
    loopDirection = "forward",
  },
}

-- ---- sheet construction ---------------------------------------------------
-- Faithful to the plugin template, with the Animate metadata read from disk.

local function readFile(relPath)
  local path = system.pathForFile(relPath, system.ResourceDirectory)
  if path == nil then
    return nil
  end
  local file = io.open(path, "r")
  if file == nil then
    return nil
  end
  local contents = file:read("*a")
  io.close(file)
  return contents
end

local function animateOptions()
  local contents = readFile("App/" .. M.book .. "/assets/" .. M.properties.sheetInfo)
  if contents == nil then
    print("[sprite] Animate metadata not found:", tostring(M.properties.sheetInfo))
    return nil
  end
  local doc = json.decode(contents)
  if doc == nil or doc.frames == nil then
    print("[sprite] Animate metadata is not the expected JSON shape:", tostring(M.properties.sheetInfo))
    return nil
  end
  local info = { frames = {} }
  for i = 1, #doc.frames do
    local f = doc.frames[i].frame
    local s = doc.frames[i].spriteSourceSize or { x = 0, y = 0, w = f.w, h = f.h }
    info.frames[i] = {
      x = f.x, y = f.y, width = f.w, height = f.h,
      sourceX = s.x, sourceY = s.y, sourceWidth = s.w, sourceHeight = s.h,
    }
  end
  info.sheetContentWidth = doc.meta and doc.meta.size and doc.meta.size.w or M.properties.sheetContentWidth
  info.sheetContentHeight = doc.meta and doc.meta.size and doc.meta.size.h or M.properties.sheetContentHeight
  return info
end

local function texturePackerOptions()
  local modulePath = ("App." .. M.book .. ".assets." .. M.properties.sheetInfo)
    :gsub("/", ".")
    :gsub("%.lua$", "")
  local ok, sheetInfo = pcall(require, modulePath)
  if not ok or sheetInfo == nil or sheetInfo.frames == nil then
    print("[sprite] TexturePacker metadata not loadable:", modulePath)
    return nil
  end
  return { frames = sheetInfo.frames }
end

local options
if M.properties.sheetType == "TexturePacker" then
  options = texturePackerOptions()
elseif M.properties.sheetType == "Animate" then
  options = animateOptions()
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

-- The sheet is built at load time, exactly as the exporter's version does; a page with unusable
-- metadata therefore fails loudly here instead of drawing an empty stage.
M.sheet = graphics.newImageSheet(
  "App/" .. M.book .. "/assets/" .. M.properties.filename, system.ResourceDirectory, options)

-- The sprite object is created by the plugin's layer_spritesheet.create, which copies the target
-- rect's x/y once. By the time the page is shown the sprite is back at 0,0 — the editor re-applies
-- the layer's own mX/mY (nil in the generated base file) after create, and that write wins. Both our
-- sheet and the reference uma.png probe landed at 0,0, so this is the page's construction path, not
-- the asset. Put the sprite back on its target in didShow, which runs after the editor's pass.
function M:didShow(UI)
  -- Deferred on purpose. At create time `app.getPosition` still returns 0,0 (the skin has not
  -- settled the content size), and the editor re-applies the layer's own mX/mY right after create,
  -- so both the target rect and the sprite start life at 0,0. 150 ms later the target is where it
  -- belongs; move the sprite onto it and re-apply the display size.
  timer.performWithDelay(400, function()
    local target = UI.sceneGroup and UI.sceneGroup[self.properties.target]
    local px, py = (layerProps.mX or 0), (layerProps.mY or 0)
    if target ~= nil then
      px, py = target.x, target.y
    end
    if px == 0 and py == 0 then
      px, py = app.getPosition(layerProps.x, layerProps.y)
    end
    for _, obj in ipairs(self.objs or {}) do
      obj.x, obj.y = px, py
      if self.layerProps.imageWidth then
        obj:scale(self.layerProps.imageWidth / obj.contentWidth,
                  self.layerProps.imageHeight / obj.contentHeight)
      end
      print(string.format("[sprite] %s placed %.1f,%.1f (want %.1f,%.1f) drawn %.0fx%.0f",
        tostring(obj.name), obj.x, obj.y, px, py, obj.width, obj.height))
    end
  end)
end

function M:didHide(UI)
end

return require("components.kwik.layer_spritesheet").set(M)
