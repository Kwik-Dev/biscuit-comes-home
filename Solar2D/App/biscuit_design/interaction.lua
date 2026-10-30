local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { t_button = { class= { "button" } } }, { t_flash = { class= { "button" } } }, { t_drag = { class= { "drag" } } }, { t_scroll_txt = { class= { "text" } } }, { content = { class= { "group" } } }, { t_scroll = { class= { "scroll" } } }, { t_spin = { class= { "spin" } } }, { l1 = { class= { "text" } } }, { l2 = { class= { "text" } } }, { l3 = { class= { "text" } } }, { l4 = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home", "go_flash" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
