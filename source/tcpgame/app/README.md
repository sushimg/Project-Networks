# App

**Describes:** `source/tcpgame/app`

This package is the composition root: it parses the command line and builds one side of a match.
It is the only place that names concrete classes.

## Entry points

| Name | Does |
| --- | --- |
| `main` | `tcpgame serve ...` and `tcpgame connect ...` |
| `Program` | Connection, referee, player, views and session of one run |

The commands and switches are in [Setup](../../../docs/getting_started/SETUP.md).

## Dependencies

Every other package of `tcpgame`.
