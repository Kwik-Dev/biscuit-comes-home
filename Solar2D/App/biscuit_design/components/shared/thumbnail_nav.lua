-- Option page O1-A: the book's index built from the shipped thumbnail navigator.
--
-- docs/DESIGN-BOOK-PAGES.md §2.1a. This is *project* code, not a layer: kNavi is not a Kwik
-- class, so it cannot be expressed as a `kwik layer add`. It is called from the page's
-- `onInit`, which Scripts/design_build.sh patches in after the layers exist.
--
-- Three things about the shipped navigator worth knowing before reading the wiring:
--
--   * it takes its own params table plus the live `UI`; without `UI` it cannot read
--     `UI.props.scenes` or `app.props.thumbDir`;
--   * it positions itself against `display.safeActualContent*` and wraps itself in its own
--     overlay group — it is a slide-in navigator, not an in-page grid (that is what the
--     `thumbnailNavigation_grid` option is for);
--   * its tap handler navigates *and* calls `app:showView("components.<page>.index")`, which
--     is the editor's router name and does not exist at runtime. That call prints an
--     "ERROR showView … not found" block after our navigation has already run. It is noise,
--     not a failure; if it ever becomes one, this page loses the O1 comparison on purpose.
--
-- The whole create is wrapped in pcall: an option page must report that an option failed,
-- not take the book down with it.

local M = {}

local function naviListener(page)
  local composer = require("composer")
  composer.gotoScene("App.biscuit_design." .. page, { effect = "fade", time = 300 })
end

function M.create(UI)
  local ok, err = pcall(function()
    local kNavi = require("kNavi")
    local props = {
      UI = UI,
      thumbnailWidth = 220,     -- displayed at /4 => 55
      thumbnailHeight = 330,    -- displayed at /4 => 82.5
      direction = "left",       -- vertical strip down the left edge, scrolls
      exclude = { "thumbnailNavigation", "thumbnailNavigation_grid" },
      alpha = 0.9,
      backColor = { 242, 232, 216 },
    }
    local nav = kNavi.new(props, naviListener)
    UI.sceneGroup:insert(nav.group)
    UI.kNavi = nav
    print("[thumbnailNavigation] kNavi created:", #UI.props.scenes, "scenes")
  end)
  if not ok then
    print("[thumbnailNavigation] component failed:", tostring(err))
    local note = display.newText({
      text = "kNavi failed — see the console. Use thumbnailNavigation_grid.",
      x = display.contentCenterX,
      y = display.contentCenterY,
      width = display.safeActualContentWidth - 40,
      fontSize = 14,
      align = "center",
    })
    note:setFillColor(0.6, 0.1, 0.1)
    UI.sceneGroup:insert(note)
  end
end

return M
