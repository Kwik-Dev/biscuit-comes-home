-- `sprite` class for the three sheet benches (pages `sprite`, `sprite_texturepacker`,
-- `sprite_animate`).
--
-- This is a near-verbatim copy of the shipped reference
-- (`kwik5-sample-books/Solar2D/App/replacement/components/sprite/layers/ellipse_0_sprite.lua`),
-- which is the only sprite implementation on this rig known to draw: on the reference page the
-- plugin recorder shows the page at 61 colours and `display.save(stage)` shows the sprites at
-- 2914. Our earlier version re-implemented the runtime half (its own group, `target.alpha = 0`,
-- a `"<target>_sheet"` key and a 400 ms re-position timer) and rendered the whole stage black
-- (recorder: 1 colour). The plugin's `layer_spritesheet.set(M)` does all of that itself:
--
--   display.newSprite(sheet, sequenceData) -> obj.x/obj.y from the target -> scale to
--   layerProps.imageWidth/imageHeight -> name -> play -> sceneGroup:insert(obj) -> target.alpha = 0
--
-- So this file only builds `options`, creates the sheet, and hands over. Nothing else.
--
-- What the three benches prove is the `options` branch, and that is exactly the difference below:
--
--   uniform-sized  a grid: width/height/numFrames/sheetContent*
--   TexturePacker  per-frame rectangles from assets/sprites/<name>.lua
--   Animate        Adobe Animate JSON from assets/sprites/<name>.json
--
-- `book` is hardcoded: the runtime resolves images as `App/<book>/assets/<filename>`.
local parent,root, M = newModule(...)
local layerProps = require(M.layerMod).layerProps or {}
local json = require("json")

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
--
local options = nil
if M.properties.sheetType == "TexturePacker" then
  --
  local path = "App."..M.book..".assets."..M.properties.sheetInfo
  path = path:gsub("/", ".")
  path = path:gsub(".lua", "")
  --
  local sheetInfo = require(path)
  options = {frames = sheetInfo.frames}
  --
elseif M.properties.sheetType == "Animate" then
  --
  local function newSheetInfo()
    local sheetInfo = {}
    sheetInfo.frames = {}
    local jsonFile = function(filename)
      local path = system.pathForFile("App/"..M.book.."/assets/"..filename, system.ResourceDirectory)
      local contents
      local file = io.open(path, "r")
      if file then
        contents = file:read("*a")
        io.close(file)
        file = nil
      end
      return contents
    end
    --
    local animateJson = json.decode(jsonFile(M.properties.sheetInfo))
    for i = 1, #animateJson.frames do
      local frame = animateJson.frames[i].frame
      local spriteSourceSize = animateJson.frames[i].spriteSourceSize
      sheetInfo.frames[i] = {
        x = frame.x, y = frame.y, width = frame.w, height = frame.h,
        sourceX = spriteSourceSize.x, sourceY = spriteSourceSize.y,
        sourceWidth = spriteSourceSize.w, sourceHeight = spriteSourceSize.h,
      }
    end
    sheetInfo.sheetContentWidth = animateJson.meta.size.w
    sheetInfo.sheetContentHeight = animateJson.meta.size.h
    return sheetInfo
  end
  --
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
---
M.sheet = graphics.newImageSheet("App/"..M.book.."/assets/"..M.properties.filename, system.ResourceDirectory, options)
--
return require("components.kwik.layer_spritesheet").set(M)
