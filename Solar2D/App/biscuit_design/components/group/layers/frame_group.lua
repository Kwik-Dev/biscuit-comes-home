-- checked-in `group` class for the frame (docs/DESIGN-BOOK-PLAN.md D9).
--
-- `members` is a list, so it cannot be written by `kwik layer set`; the file is checked in and
-- copied with `--layer ...@group`. page_group.lua re-parents the named scene objects into a
-- display.newGroup, which is what makes one `layer.showHide` move the whole chrome at once.
--
-- `group_annotated` gains three more members (r1, r2, r3). That is the entire difference
-- between the two option pages, and it is a one-line edit in its own copy of this file.
local parent,root, M = newModule(...)

local M = {
  name       = "frame",
  members    = { "card", "kicker", "title", "plate", "body" },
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
