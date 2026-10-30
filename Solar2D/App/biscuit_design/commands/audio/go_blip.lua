local ActionCommand = {}
local AC           = require("commands.kwik.actionCommand")
--
-----------------------------
-----------------------------
function ActionCommand:new()
    local command = {}
    --
    function command:execute(params)
        local UI         = params.UI
        local sceneGroup = UI.sceneGroup
        local layers      = UI.layers
    local event      = params.event or {}
    local obj        = event.target
    --
    -- local alert = native.showAlert("Alert", "Hello", { "OK" } )
    -- printKeys(event.target)
    -- local conditions = require("App." .. UI.book..".common.conditions")
    -- local expressions = require("App." .. UI.book.."common.expressions")
    --
  
    
    

    
      
     
      obj = UI.audios["design_blip"]
      AC.Audio:play(UI, obj, 1, 0, 0, 0, 8, "")
     
      
      
      
      
      
      
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    end
    return setmetatable( command, {__index=AC})
end
--
ActionCommand.model = [[
{"actions":[{"command":"audio.play","params":{"channel":1,"delay":0,"fadein":0,"listener":"","loops":0,"target":"design_blip","volume":8}}],"name":"go_blip"}
]]
--
return ActionCommand