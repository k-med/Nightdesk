-- Preserve a usable path when Yazi shares a window with a terminal.
Header:children_add(function(self)
  if self._area.w < 48 then return "" end
  local hint = self._area.w >= 84 and "g a  Albums   g s  Git   c p  Path   ~  Keys" or "g  Places   ~  Keys"
  return ui.Span(hint):fg("#b39fcd")
end, 1100, Header.RIGHT)

require("term-branch"):setup()
