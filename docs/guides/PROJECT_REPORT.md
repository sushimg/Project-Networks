# TCP Game: project report

**Describes:** `source/tcpgame`, `tests/support/sample_run.py`

Computer Networks term project. Team: Mustafa Garip (reviewer), Boran Cem Göksu, Samed Can
Canbeyli, Başar Metin, Murat Kayra Pamukçu.

## 1. Introduction and architecture

The game is one Python program started twice. `tcpgame serve` listens on a TCP port and
`tcpgame connect` joins it; there is no third server. Each side is played by a human or by the
machine.

```
app                                         composes everything, parses the command line
session  net  console  players  timeline    adapters; none imports another
ports                                       PeerLink, Player, MatchObserver, Clock
game                                        events, state, the referee
protocol                                    packets, history, validity
```

Dependencies point downwards only, and `python -m tools check` enforces it. `protocol` and `game`
do no I/O and use no clock or randomness, so the same events always give the same state.

**One move.** The client's player produces an event. The client sends it as a `proposal` and
changes nothing yet. The server asks the referee whether it may happen, applies it and sends a
`commit` with a digest of the new state. The client applies the same event to its own referee and
compares the digest. Both then update the screen, the log and the graph.

**How to run.** Python 3.12 or newer, then from the repository root:

```
pip install -e .
tcpgame serve                 # first terminal
tcpgame connect               # second terminal
```

Add `--player machine --no-traps --no-pretend` to one of them for the auto-mode demo. The full
walkthrough is in `tutorial.md`.

## 2. Message format

Plain TCP carries one JSON object per line, UTF-8, at most 64 KiB with the newline. Every object
has `format_version` (1) and `type`.

| `type` | Direction | Other fields |
| --- | --- | --- |
| `settings` | server to client, once | `time_limit_seconds` |
| `proposal` | client to server | `after_index`, `event` |
| `commit` | server to client | `index`, `event`, `digest` |
| `refusal` | server to client | `after_index`, `reason` |

An `event` has `type` (`packet`, `error`, `timeout`, `end`) and `side` (`client`, `server`); a
packet also has `packet` with the integers `seq`, `ack`, `rwnd` and `length`.

```json
{"format_version":1,"type":"proposal","after_index":0,"event":{"type":"packet","side":"client","packet":{"seq":0,"ack":0,"rwnd":100,"length":10}}}
{"format_version":1,"type":"commit","index":4,"event":{"type":"error","side":"server"},"digest":"<64 hex digits>"}
```

`ERROR` is the event `{"type":"error","side":...}`: it carries no `seq`, `ack`, `rwnd` or
`length`. Impossible packets travel like any other, so the four values may be negative; they are
limited to 2^32 in size. A line that is not exactly one valid message ends the match with one
line of text.

## 3. Validity rules

Before judging a packet from side S, the program derives from the history what S may send now.
A packet breaking any rule below is impossible. All broken rules are reported, after a ruling.

The examples follow these two packets: the client sent `0 0 100 10`, the server `0 10 100 20`
(`seq ack rwnd len`). The client is next: `seq` 10, possible acks 0 and 20, window 100.

| Rule | Impossible when | TCP reason | Example |
| --- | --- | --- | --- |
| `LEN-1` | `len < 1` | The game requires data in every packet | `10 20 100 0` |
| `LEN-2` | `len` exceeds the free window | A sender never sends more than the receiver advertised | `10 20 100 101` |
| `SEQ-1` | `seq` is not the next byte | Bytes are numbered without gaps; going back needs three duplicate acks | `11 20 100 10` |
| `ACK-1` | `ack` is not reachable | Acks are cumulative, never decrease and never cover data not received | `10 21 100 10` |
| `WND-1` | `rwnd` below its minimum | The window closes only as received data fills the buffer | `10 20 79 10` |

**What S may send.**

- *Sequence number.* S continues after its last packet. When the same ack has arrived four times
  while S has unacknowledged data (three duplicates), S goes back to it and resends from there,
  one packet per turn (Go-Back-N). Three further duplicates send it back again. There is no
  retransmission timer. An ack repeated while nothing is in flight is a window update, not a
  duplicate.
- *Acknowledgment.* S may repeat its previous ack, which covers pretending a loss, or advance to
  the end of a segment that arrived in order. It cannot stop inside a segment.
- *Window.* The minimum is the previous `rwnd` minus the bytes this packet newly acknowledges.
  Data that S did not accept never entered the buffer. Any larger value is possible.
- *Length.* At most `peer's ack + peer's rwnd - seq`. If that is zero, one byte is allowed when
  the peer advertised `rwnd = 0` (zero window probe) or when both sides are blocked.

## 4. rwnd = 0

**The side that closed the window moves next and carries the time penalty.** The blocked side has
no data it is allowed to send, so penalising it would punish it for obeying TCP. In TCP the
receiver restarts the flow with a window update, and the closer is that receiver.

While the window is closed:

- the closer must send another packet, the window update, or lose a point for each expired limit;
- the blocked side may wait, declare `ERROR`, or send a one byte zero window probe;
- if both sides are blocked, turns alternate and each may send one byte, so the game cannot stall.

The same turn applies when the window is merely full of unacknowledged data, without the probe.

## 5. Scoring

The referee notes the first impossible packet and tells nobody.

| What happens | Points | Then |
| --- | --- | --- |
| The receiver declares `ERROR` (scenario 1) | receiver +1 | cancel from the impossible packet |
| The receiver replies, the sender declares `ERROR` (scenario 2) | sender +1 | cancel |
| The receiver replies, the sender sends a packet (scenario 3) | -1 each | cancel, that packet included |
| `ERROR` with no impossible packet | that side -1 | the turn stays; no second `ERROR` before a packet |
| No answer in time | obliged side -1 | the turn stays, the timer restarts |

`ERROR` is refused when the last packet is the declarer's own. The refusal depends only on what
both players see, so it cannot reveal that a packet was impossible.

**Both sides agree** because only the server orders events and only the server creates timeouts.
Each `commit` carries the SHA-256 of the whole match state; a difference ends the match with the
number of the event. A proposal built before the packets changed is refused, so no packet is
judged against packets its sender had not seen.

## 6. Auto mode

The machine keeps no memory of the game. It reads the history, like a player would.

**Detecting errors.** It finds the first packet that breaks a rule given the packets before it.
If that packet is the human's, the machine declares `ERROR`. If it is its own and the human has
replied, it declares `ERROR` too. It therefore misses nothing.

**Building packets.** `seq` is the only legal one; `ack` covers everything that arrived; `rwnd`
is random between `max(minimum, 50)` and 100; `len` is random from 1 to at most 20 and never more
than the free window.

**Pretending** (15% of packets, off with `--no-pretend`): it repeats its previous ack.

**Traps** (15% of packets, off with `--no-traps`): it changes exactly one field to a value the
rules forbid, so a trap is always impossible and never merely unusual.

`--seed N` repeats the same moves. In the closed window turn, if the machine is the blocked side
it only declares `ERROR` or waits.

## 7. Sample run

One two-player game covering the six graded cases: 1 (events 1-4), 2 (5-10), 3 (11-16), 4 (17-23,
with the timeout at 19), 5 (24-27), 6 (29-34). It was produced by the program itself through
`python -m tests.support.sample_run`, two processes over a localhost socket.

![Packet timeline of the sample run](SAMPLE_RUN_GRAPH.png)

The log both programs wrote, without its time column:

```
#1  client -> server   seq=0 ack=0 rwnd=100 len=10
    score  server 0 : 0 client
#2  server -> client   seq=0 ack=10 rwnd=100 len=20
    score  server 0 : 0 client
#3  client -> server   seq=10 ack=20 rwnd=100 len=10
    score  server 0 : 0 client
#4  server -> client   seq=20 ack=20 rwnd=100 len=10
    score  server 0 : 0 client
#5  client -> server   seq=20 ack=30 rwnd=100 len=10
    score  server 0 : 0 client
#6  server -> client   seq=30 ack=20 rwnd=100 len=5
    score  server 0 : 0 client
#7  client -> server   seq=30 ack=35 rwnd=100 len=10
    score  server 0 : 0 client
#8  server -> client   seq=35 ack=20 rwnd=100 len=5
    score  server 0 : 0 client
#9  client -> server   seq=40 ack=40 rwnd=100 len=10
    score  server 0 : 0 client
#10  server -> client   seq=40 ack=20 rwnd=100 len=5
    score  server 0 : 0 client
#11  client -> server   seq=20 ack=45 rwnd=100 len=10
    score  server 0 : 0 client
#12  server -> client   seq=45 ack=30 rwnd=100 len=5
    score  server 0 : 0 client
#13  client -> server   seq=30 ack=50 rwnd=100 len=10
    score  server 0 : 0 client
#14  server -> client   seq=50 ack=40 rwnd=100 len=5
    score  server 0 : 0 client
#15  client -> server   seq=40 ack=55 rwnd=100 len=10
    score  server 0 : 0 client
#16  server -> client   seq=55 ack=50 rwnd=100 len=5
    score  server 0 : 0 client
#17  client -> server   seq=50 ack=60 rwnd=100 len=100
    score  server 0 : 0 client
#18  server -> client   seq=60 ack=150 rwnd=0 len=5
    score  server 0 : 0 client
#19  server ran out of time
    >> no answer within the time limit: server -1
    score  server -1 : 0 client
#20  client -> server   seq=150 ack=65 rwnd=100 len=1
    score  server -1 : 0 client
#21  server -> client   seq=65 ack=151 rwnd=50 len=5
    score  server -1 : 0 client
#22  client -> server   seq=151 ack=70 rwnd=100 len=30
    score  server -1 : 0 client
#23  server -> client   seq=70 ack=181 rwnd=100 len=5
    score  server -1 : 0 client
#24  client -> server   seq=181 ack=75 rwnd=60 len=10
    score  server -1 : 0 client
#25  server -> client   ERROR
    >> ERROR was right: the impossible packet was caught: server +1
    cancelled: client -> server   seq=181 ack=75 rwnd=60 len=10
    why impossible: WND-1: rwnd 60 is below the minimum 95
    score  server 0 : 0 client
#26  client -> server   seq=181 ack=75 rwnd=100 len=10
    score  server 0 : 0 client
#27  server -> client   ERROR
    >> wrong ERROR: no impossible packet had been sent: server -1
    score  server -1 : 0 client
#28  server -> client   seq=75 ack=191 rwnd=100 len=5
    score  server -1 : 0 client
#29  client -> server   seq=999 ack=80 rwnd=100 len=10
    score  server -1 : 0 client
#30  server -> client   seq=80 ack=191 rwnd=100 len=5
    score  server -1 : 0 client
#31  client -> server   ERROR
    >> the sender reported its own impossible packet: client +1
    cancelled: client -> server   seq=999 ack=80 rwnd=100 len=10
    cancelled: server -> client   seq=80 ack=191 rwnd=100 len=5
    why impossible: SEQ-1: seq 999 is not 191; going back needs three duplicate acks
    score  server -1 : 1 client
#32  client -> server   seq=191 ack=85 rwnd=100 len=10
    score  server -1 : 1 client
#33  server -> client   seq=80 ack=191 rwnd=100 len=5
    score  server -1 : 1 client
#34  client -> server   seq=201 ack=85 rwnd=100 len=10
    >> nobody noticed the impossible packet: server -1, client -1
    cancelled: client -> server   seq=191 ack=85 rwnd=100 len=10
    cancelled: server -> client   seq=80 ack=191 rwnd=100 len=5
    cancelled: client -> server   seq=201 ack=85 rwnd=100 len=10
    why impossible: ACK-1: ack 85 is not one of the possible acks: 75, 80
    score  server -2 : 0 client
#35  client -> server   seq=191 ack=80 rwnd=100 len=10
    score  server -2 : 0 client
#36  server -> client   seq=80 ack=201 rwnd=100 len=5
    score  server -2 : 0 client
#37  client ended the match
    score  server -2 : 0 client
```

## 8. Member contributions

The work is divided by design topic, with one owner each. The table gives the responsibility of
each member as the design assigns it. It is not a record of who wrote each line; the commit
history shows who committed each change.

| Member | Design topic | Responsible for | Demo cases |
| --- | --- | --- | --- |
| Samed Can Canbeyli | Protocol | `protocol`: send constraints, Go-Back-N, the window and the five validity rules | 1, 2, 3 |
| Boran Cem Göksu | Game rules | `game`: turns, `ERROR`, scoring, cancellation and `rwnd = 0` | 4, 5, 6 |
| Başar Metin | Session | `session`, `net`, `app`: sockets, message format, event order, timer and command line | all |
| Murat Kayra Pamukçu | Players and views | `players`, `console`, `timeline`: machine player, screen, log and timeline graph | auto mode, graph |
| Mustafa Garip | Integration | `ports`, tools and tests: interfaces, review, end to end demo tests and submission | all |
