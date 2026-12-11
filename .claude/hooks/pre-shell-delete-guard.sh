#!/bin/bash
# Block shell commands that delete files or directories.
# Enforces CommonClaude CLAUDE.md §1.1 No File Deletion for the Bash and
# PowerShell tools. Unwanted files are moved into _to_delete/ instead,
# and the user does the actual deletion.
set -euo pipefail

input=$(cat)
command=$(
    echo "$input" \
        | jq -r '.tool_input.command // empty'
)

if [[ -z "$command" ]]; then
    exit 0
fi

# A command word must start the command or follow a separator, so that
# words such as "format" or "order" do not match "rm" or "rd".
start='(^|[;&|({`[:space:]])'
end='([[:space:]]|$)'

patterns=(
    # POSIX shell
    "${start}rm${end}"
    "${start}rmdir${end}"
    "${start}unlink${end}"
    "${start}shred${end}"
    "find[[:space:]].*-delete"
    "git[[:space:]]+clean"
    "git[[:space:]]+rm${end}"
    # Windows cmd and PowerShell
    "${start}(del|erase|rd)${end}"
    "${start}[Rr]emove-[Ii]tem"
    "${start}(ri|rmdir)[[:space:]]"
    "\[[Ss]ystem\.[Ii][Oo]\.(File|Directory)\]::Delete"
    # Python, Node
    "shutil\.rmtree"
    "os\.(remove|unlink|rmdir|removedirs)"
    "\.unlink\("
    "\.rmdir\("
    "fs\.(rm|rmSync|unlink|unlinkSync|rmdir|rmdirSync)"
    "rimraf"
)

for pat in "${patterns[@]}"; do
    if echo "$command" | grep -Eq -- "$pat"; then
        cat >&2 <<ERRMSG
BLOCKED: command appears to delete files
matching pattern: $pat
CommonClaude CLAUDE.md §1.1 forbids deletion. Move the target into
_to_delete/ with "mv -n" after showing its full path, and let the
user delete it. If the match is only text (for example a commit
message), pass the text through a file instead (git commit -F).
ERRMSG
        exit 2
    fi
done

exit 0
