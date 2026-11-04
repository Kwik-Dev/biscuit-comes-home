-- Framing check for the biscuit_design book — measure only, never move.
--
-- History (read this before "fixing" it again):
--   The first version of this module moved UI.sceneGroup so that the page plate's centre
--   landed on the content centre. Its centre() helper averaged
--       probe:localToContent(0, 0)          -- the object's origin = its centre (anchorX/Y = 0.5)
--   with
--       probe:localToContent(probe.width, probe.height)
--   which is centre + (w, h), not the bottom-right corner. The average therefore came out
--   centre + (w/2, h/2) — 720,455 for a 480x320 plate in a 960x590 content, which is exactly
--   what the log printed. The plugin's layer_image had already centred the page correctly, so
--   the module then shifted every page up-left by a quarter of its size. That is the
--   "content is not centered" defect.
--
-- The reference book (~/GitHub/kwik5-sample-books/Solar2D/App/book) has no such module: its
-- layers use x = 1920/2, y = 1280/2 and the plugin's transform centres them. This module now
-- only reports, so a regression shows up in the log instead of in the pixels.
--
-- Scope: `App/biscuit_design` only — nothing under `custom/`, the plugin, or the biscuit book.

local M = {}

local done = {}

-- find the page plate: it may be a direct child, or re-parented into the `group` class' display
-- group (`group`/`group_annotated` do exactly that), so look two levels deep and keep the largest.
local function biggest(obj, best)
  if obj == nil then return best end
  if obj.width ~= nil and obj.height ~= nil and obj.width > 100 and obj.height > 100 then
    if best == nil or (obj.width * obj.height) > (best.width * best.height) then
      best = obj
    end
  end
  if obj.numChildren ~= nil then
    for i = 1, obj.numChildren do
      best = biggest(obj[i], best)
    end
  end
  return best
end

local function pageObject(group)
  return biggest(group, nil)
end

function M.apply(UI)
  local group = UI.sceneGroup
  if group == nil or done[UI.page] then
    return
  end

  -- Only `card`/`bg` identify the page plate. The fallback to "largest child" was wrong on the
  -- component page, where the biggest object is the kNavi strip (2156x590 on the earlier build).
  local probe = group["card"] or group["bg"]
  if probe == nil then
    -- layers arrive after onInit: the scene list ends with `bg`, so retry for up to a second
    local tries = 0
    local function retry()
      tries = tries + 1
      local p = group["card"] or group["bg"]
      if p ~= nil then
        M.apply(UI)
      elseif tries < 12 then
        timer.performWithDelay(200, retry)
      else
        print("[framing:" .. tostring(UI.page) .. "] no card/bg layer found — skipped")
      end
    end
    timer.performWithDelay(200, retry)
    return
  end
  done[UI.page] = true

  -- (0,0) in a display object whose anchor is 0.5 IS its centre in content space.
  local cx, cy = probe:localToContent(0, 0)
  local want_x, want_y = display.contentWidth / 2, display.contentHeight / 2
  local dx, dy = cx - want_x, cy - want_y
  -- the plate is authored at 480x320 in a 960x590 content, so its centre is the page centre;
  -- a 2 px tolerance accepts rounding and rejects a real shift (a quarter-page is ~120 px).
  local ok = math.max(math.abs(dx), math.abs(dy)) <= 2

  print(string.format(
    "[framing:%s] content %.0fx%.0f · plate %.0fx%.0f · centre %.1f,%.1f (want %.1f,%.1f) %s (%.1f,%.1f px)",
    tostring(UI.page), display.contentWidth, display.contentHeight,
    probe.width, probe.height, cx, cy, want_x, want_y,
    ok and "PASS" or "FAIL", dx, dy))

  return ok
end

return M
