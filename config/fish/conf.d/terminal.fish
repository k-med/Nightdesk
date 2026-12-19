# Expose the launchers from login shells as well as Kitty sessions.
fish_add_path --path ~/.local/bin
if status is-interactive; and type -q zoxide; and not functions -q z
    zoxide init fish | source
end
