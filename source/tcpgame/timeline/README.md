# Timeline

**Describes:** `source/tcpgame/timeline`

This package draws the packet flow graph. Layout and drawing are apart, so the layout is tested
without Matplotlib.

## Entry points

| Name | Does |
| --- | --- |
| `build_timeline` | Records to arrows and notes; marks retransmissions, duplicate acks, cancels |
| `GraphRenderer` | Draws a `Timeline`, or saves it as PNG |
| `GraphWriter` | A `MatchObserver` that keeps the PNG up to date on its own thread |
| `LiveWindow` | A `MatchObserver` with a window, drawn on the main thread (`--show-graph`) |

## Dependencies

`tcpgame.protocol`, `tcpgame.game`, `tcpgame.ports` and Matplotlib.
