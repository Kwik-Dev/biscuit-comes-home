local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { card={} }, { kicker = { class= { "text" } } }, { title = { class= { "text" } } }, { home = { class= { "button" } } }, { plate={} }, { body = { class= { "text" } } }, { f_system_lbl = { class= { "text" } } }, { f_system = { class= { "text" } } }, { f_roboto_lbl = { class= { "text" } } }, { f_roboto = { class= { "text" } } }, { f_roboto_bold_lbl = { class= { "text" } } }, { f_roboto_bold = { class= { "text" } } }, { f_noto_lbl = { class= { "text" } } }, { f_noto = { class= { "text" } } }},
      audios = { },
      groups = { },
      timers = { },
      variables = { },
      page = { }
    },
    commands = { "go_home" },
    onInit = function(UI) require("App.biscuit_design.components.shared.framing").apply(UI); require("App.biscuit_design.components.shared.capture").apply(UI) end
})
--
return scene
