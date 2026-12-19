-- Read the symbolic branch on directory changes. Leave full Git status on demand.
local M = {}

function M:setup()
  Header:children_add(function(header)
    if self.directory ~= tostring(header._current.cwd) or not self.branch then return "" end
    if header._area.w < 68 then return "" end
    local name = ui.truncate(self.branch, { max = 22 })
    return ui.Span(" " .. name .. "   "):fg("#a7d8b0")
  end, 1005, Header.RIGHT)
  ps.sub("cd", function() ya.emit("plugin", { "term-branch" }) end)
end

local directory = ya.sync(function()
  local cwd = cx.active.current.cwd
  if cwd.spec.is_regular then return tostring(cwd) end
end)

local update = ya.sync(function(state, cwd, name)
  if tostring(cx.active.current.cwd) ~= cwd then return end
  state.directory, state.branch = cwd, name
  ui.render()
end)

function M:entry()
  local cwd = directory()
  if not cwd then return end
  local result = Command("git"):arg({ "-C", cwd, "symbolic-ref", "--quiet", "--short", "HEAD" }):output()
  local name = result and result.status.success and result.stdout:match("[^%c]+") or nil
  update(cwd, name)
end

return M
