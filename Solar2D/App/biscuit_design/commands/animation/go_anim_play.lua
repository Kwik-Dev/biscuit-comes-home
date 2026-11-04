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
  
    
    
      
      
      
        obj = UI.animations["a_blink_blink"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    
    
      
      
      
        obj = UI.animations["a_bounce_bounce"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    
    
      
      
      
        obj = UI.animations["a_linear_linear"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    
    
      
      
      
        obj = UI.animations["a_path_path"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    
    
      
      
      
        obj = UI.animations["a_pulse_pulse"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    
    
      
      
      
        obj = UI.animations["a_rotation_rotation"]
        AC.Animation:play(obj)
      
      
      
    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    

    
  
    end
    return setmetatable( command, {__index=AC})
end
--
ActionCommand.model = [[
{"actions":[{"command":"animation.play","params":{"target":"a_blink_blink"}},{"command":"animation.play","params":{"target":"a_bounce_bounce"}},{"command":"animation.play","params":{"target":"a_linear_linear"}},{"command":"animation.play","params":{"target":"a_path_path"}},{"command":"animation.play","params":{"target":"a_pulse_pulse"}},{"command":"animation.play","params":{"target":"a_rotation_rotation"}}],"name":"go_anim_play"}
]]
--
return ActionCommand