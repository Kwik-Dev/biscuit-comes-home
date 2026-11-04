-- checked-in `group` class for the scroll contents (page `interaction`).
--
-- layer_scroll.lua only resolves `contents` for `type = "group"` or `"page"`, and for a group it
-- reads `UI.groups[properties.contents]` — i.e. the contents must be a *group layer*, not a bare
-- text layer. Without this the class dies on `contents.x` (layer_scroll.lua:141).
local parent,root, M = newModule(...)

local M = {
  name       = "content",
  members    = { "t_scroll_txt" },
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
