-- Page capture for the design book — save what the page actually draws.
--
-- `kwik screenshot` / `kwik record` photograph the Simulator *window*, which in editor mode shows the
-- Kwik editor viewport (card gradient + the green 480x320 guide) rather than the page presentation.
-- This module asks the renderer for the page group itself and writes it to the app's Documents
-- directory, so the PNG has no editor chrome and no window crop.
--
--   display.save(UI.sceneGroup, { filename = "page_<page>.png", baseDir = system.DocumentsDirectory })
--
-- Files land in the project sandbox:
--   ~/Library/Application Support/Corona Simulator/<sandbox>/Documents/page_<page>.png
--
-- Scope: `App/biscuit_design` only. Remove the call once the page set is captured.

local M = {}

local done = {}

-- Review-clip recorder. When `RECORD_FRAMES` is present in the resource directory (the marker file
-- a build step creates and removes), the `record` page saves 90 consecutive frames of its own page
-- group at 15 fps into Documents. `Scripts/record_clip.sh` crops them to the page area and encodes
-- out/biscuit_design.mp4. That is a real recording of the page — the plugin recorder photographs the
-- editor viewport and came out as a quarter-page crop (auditor).
local RECORD_FRAMES = system.pathForFile("RECORD_FRAMES", system.ResourceDirectory) ~= nil


-- diagnostic: list every object in the page group with its content-space position and size
-- local function dump(obj, depth, n, page)
--   if obj == nil or depth > 2 or n[1] > 70 then return end
--   local name = obj.name or "?"
--   local x, y = 0, 0
--   local ok = pcall(function() x, y = obj:localToContent(0, 0) end)
--   if ok and obj.x ~= nil then
--     n[1] = n[1] + 1
--     print(string.format("[dump:%s]%s %s  x=%.0f y=%.0f w=%.0f h=%.0f a=%.2f type=%s cw=%.0f ch=%.0f xs=%.2f ys=%.2f path=%s",
--       tostring(page), string.rep(" ", depth), tostring(name), x, y,
--       obj.width or -1, obj.height or -1, obj.alpha or -1, tostring(obj.type),
--       obj.contentWidth or -1, obj.contentHeight or -1,
--       obj.xScale or -1, obj.yScale or -1,
--       (obj.parent and obj.parent.name or "-") .. "/" .. tostring(obj.imagePath)))
--   end
--   if obj.numChildren ~= nil then
--     for i = 1, obj.numChildren do
--       dump(obj[i], depth + 1, n, page)
--     end
--   end
-- end

function M.apply(UI)
  if UI == nil or done[UI.page] then
    return
  end
  done[UI.page] = true

  -- the group is populated during create; a short delay also lets images finish loading
  -- 1.6 s: the sync page fades its word row in over `fadeDuration` (1000 ms) after a 1 s delay
  -- (syncSound.lua:417-431), so a 700 ms capture photographed an invisible group.
  timer.performWithDelay(1600, function()
    local g = UI.sceneGroup
    if g == nil then
      print("[capture:" .. tostring(UI.page) .. "] no scene group")
      return
    end
    local name = "page_" .. tostring(UI.page) .. ".png"
    local ok, err = pcall(display.save, g, {
      filename = name,
      baseDir = system.DocumentsDirectory,
      captureOffscreenArea = true,
    })
    -- whole app surface (editor UI + page), for a "what the Simulator shows" capture
    local stage = display.getCurrentStage()
    if stage ~= nil then
      pcall(display.save, stage, {
        filename = "app_" .. tostring(UI.page) .. ".png",
        baseDir = system.DocumentsDirectory,
        captureOffscreenArea = true,
      })
    end

    -- dump(g, 0, { 0 }, UI.page)   -- operator: too noisy in the log; uncomment when diagnosing
    local plate = g["card"] or g["bg"]
    local cb = g.contentBounds
    local px, py, pw, ph = 0, 0, 0, 0
    if plate ~= nil then
      px, py = plate:localToContent(0, 0)
      pw, ph = plate.width or 0, plate.height or 0
    end
    -- GEOM x0 y0 w h  IMG xMin yMin   -> crop = (x0-xMin, y0-yMin, w, h)
    print(string.format("[capture:%s] GEOM %.1f %.1f %.1f %.1f IMG %.1f %.1f %s",
      tostring(UI.page), px - pw / 2, py - ph / 2, pw, ph,
      cb and cb.xMin or 0, cb and cb.yMin or 0, ok and "saved" or "FAIL"))
    if RECORD_FRAMES and UI.page == "record" and M.recording ~= true then
      M.recording = true
      timer.performWithDelay(600, function()
        local i = 0
        local t
        t = timer.performWithDelay(1000 / 15, function()
          i = i + 1
          pcall(display.save, g, {
            filename = string.format("rec_%03d.png", i),
            baseDir = system.DocumentsDirectory,
            captureOffscreenArea = true,
          })
          if i == 1 then
            local ok2, fh = pcall(io.open, system.pathForFile("rec_geom.txt", system.DocumentsDirectory), "w")
            if ok2 and fh then
              fh:write(string.format("%.1f %.1f %.1f %.1f %.1f %.1f\n",
                px - pw / 2, py - ph / 2, pw, ph, cb and cb.xMin or 0, cb and cb.yMin or 0))
              fh:close()
            end
          end
          if i >= 90 then
            timer.cancel(t)
            print("[record] 90 frames saved")
          end
        end, 0)
      end)
    end
  end)
end

return M
