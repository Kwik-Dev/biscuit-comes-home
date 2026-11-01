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
      thumbnailWidth  = 352,    -- /4 => 88 wide (3:2, matches the page captures)
      thumbnailHeight = 232,    -- /4 => 58 tall: kNavi uses (thumbW, thumbH) for landscape images
      direction = "top",        -- horizontal filmstrip, scrolls left/right
      exclude = { "thumbnailNavigation", "thumbnailNavigation_grid" },
      alpha = 0.9,
      backColor = { 242, 232, 216 },
    }
    local nav = kNavi.new(props, naviListener)
    UI.sceneGroup:insert(nav.group)
    UI.kNavi = nav

    -- kNavi is a full-screen slide-in drawer: it pins its strip to the left edge of the *safe
    -- content area* (kNavi.lua:220), which is 0,0..960,590 here — outside this book's 480x320
    -- page plate at 240..720 x 135..455. That is why the strip rendered down the editor rail.
    -- Moving and scaling it is project-side and leaves the shipped navigator untouched; the strip
    -- is a scrollview, so it keeps scrolling inside its new, smaller box.
    local PAGE_W, PAGE_H = 480, 320
    local strip = nav.group
    local page_left   = display.contentCenterX - PAGE_W / 2
    local page_bottom = display.contentCenterY + PAGE_H / 2
    -- The scrollview is always `display.safeActualContentWidth` wide (960 here), so at 1:1 the
    -- strip runs past the page plate and its right-hand thumbnails sit outside the card. Uniform
    -- 0.5 halves the whole strip to exactly the page width: all 15 thumbnails are visible at
    -- 22x33, which is small — that is the honest cost of a strip navigator on a 480x320 page and
    -- the reason O1-B (the baked grid) is the shipping option.
    -- 1:1 with 88x58 cells (thumbnailWidth/Height 352/232 above): 3:2 aspect, so the page captures are
    -- not squashed. The scrollview is safeActualContentWidth wide, so the strip is NOT confined to the
    -- plate and scrolls; the baked grid (O1-B) is the shipped door and shows all 15 with captions.
    local s = 1.0
    strip.xScale, strip.yScale = s, s
    strip.x = page_left
    strip.y = page_bottom - (44 + 2 * 10) * s - 10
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
