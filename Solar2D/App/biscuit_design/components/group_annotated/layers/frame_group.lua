-- checked-in `group` class for the frame (docs/DESIGN-BOOK-PLAN.md D9).
--
-- `members` is a list, so it cannot be written by `kwik layer set`; the file is checked in and
-- copied with `--layer ...@group`. page_group.lua re-parents the named scene objects into a
-- display.newGroup, which is what makes one `layer.showHide` move the whole chrome at once.
--
-- This copy is the `group_annotated` side of option pair O2: it carries the three panels and
-- their text as members (the layer names are p_r1..p_r3 / r1_txt..r3_txt), so
-- the annotation hides and moves with the frame. That is the entire difference between the pair.
local parent,root, M = newModule(...)

local M = {
  name       = "frame",
  -- O2-B: the three reuse panels belong to the frame too, so one tap hides them with the chrome.
  members    = { "card", "kicker", "title", "plate", "body", "p_r1", "p_r2", "p_r3", "r1_txt", "r2_txt", "r3_txt" },
  properties = {
    alpha     = 1,
    xScale    = 1,
    yScale    = 1,
    rotation  = 0,
    isLuaTable = false,
    x = nil,
    y = nil
  }
}

return require("components.kwik.page_group").set(M)
