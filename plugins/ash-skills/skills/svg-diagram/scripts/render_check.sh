#!/bin/sh
# Run render_check.js with a known Node. Override with SVG_NODE=/path/to/node.
NODE="${SVG_NODE:-$(command -v node)}"
exec "$NODE" "$(dirname "$0")/render_check.js" "$@"
