# TCP Game tutorial

**Describes:** `source/tcpgame/app`, `source/tcpgame/protocol`, `tests/support/sample_run.py`

Turkish version: [egitici.md](egitici.md).

Two programs, a server and a client, take turns sending packets of four numbers: `seq`, `ack`,
`rwnd` and `length`. Each packet must be possible in TCP. You may send an impossible one as a
trap, and you score when the other side misses it or you catch theirs.

## 1. Install

Needs Python 3.12 or newer. From the repository root:

Windows:

```
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Linux, macOS:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

`tcpgame --help` now works. `python -m tcpgame` is the same command.

## 2. Start a match

Open two terminals and activate the environment in both.

**Two players:**

```
tcpgame serve
tcpgame connect
```

**Against the machine** (the demo setting turns its traps and pretending off):

```
tcpgame serve --player machine --no-traps --no-pretend
tcpgame connect
```

Either program can be the machine. The client always moves first.

| Switch | Meaning |
| --- | --- |
| `--port 5000`, `--host 127.0.0.1` | Where to listen or connect |
| `--time-limit 60` | Seconds to answer (`serve` only) |
| `--player machine` | The program plays this side |
| `--no-traps`, `--no-pretend` | The machine never cheats, never pretends a loss |
| `--max-length 10` | The demo machine: sends `min(10, free window)`, rwnd stays 100 (needs `--player machine --no-pretend`) |
| `--seed 1` | The machine makes the same moves every run |
| `--show-graph` | A window that draws the timeline live |
| `--graph PATH`, `--log PATH` | Default `out/game-<side>.png` and `out/match-<side>.log` |

A side that stays idle loses a point every time the limit passes. If you will stop to explain
between moves, start the server with a long limit such as `--time-limit 600`.

To play on two computers, start the server with `--host 0.0.0.0` and give the client the
server's address: `tcpgame connect --host 192.168.1.20`.

## 3. Type a move

| You type | It does |
| --- | --- |
| `10 20 100 10` | Sends `seq=10 ack=20 rwnd=100 len=10` |
| `error` | Says the other side (or you yourself) sent something impossible |
| `history` | Lists the packets in force |
| `help` | Shows the commands |
| `quit` | Ends the match, at any time |

`Ctrl+C` also ends the match cleanly. A second `Ctrl+C` stops at once.

The screen never says whether a packet is valid. It says so only after a ruling has cancelled
the packet, with the broken rule.

## 4. Build a valid packet

Both sides start with `seq 0`, `ack 0`, `rwnd 100`.

| Value | What to type |
| --- | --- |
| `seq` | Your last `seq + len`. After three duplicate acks from the other side, the number in those acks |
| `ack` | The end (`seq + len`) of the data you accept from the other side, or your previous `ack` |
| `rwnd` | At least your previous `rwnd` minus the bytes this `ack` newly covers; larger is fine |
| `len` | From 1 up to `their ack + their rwnd - your seq` |

Example, you are the client:

```
you:    0 0 100 10      bytes 0-9
server: 0 10 100 20     it has your bytes 0-9, sends its 0-19
you:    10 20 100 10    seq continues at 10, ack 20 covers its bytes
```

**Pretending a loss** is legal: repeat your previous `ack`. It scores nothing.

**Three duplicate acks** mean the same `ack` received four times while data is unacknowledged.
Then, and not earlier, the sender goes back to that byte and sends everything from there again,
one packet per turn (Go-Back-N).

**rwnd = 0.** The side that closed the window moves again and loses the point if it is too slow.
The blocked side may wait, declare `error`, or send a one byte probe.

## 5. ERROR and the score

| What happens | Points |
| --- | --- |
| You catch the other side's impossible packet with `error` | +1 |
| Your impossible packet is missed and you report it with `error` | +1 |
| Nobody notices and you send your next packet | -1 each |
| You send `error` but nothing was impossible | -1 |
| You do not answer in time | -1 |

After the first three, every packet from the impossible one on is cancelled, and its sender
moves again from the last valid state. After a wrong `error` you must send a packet before you
may say `error` again. You cannot say `error` when the last packet is your own.

## 6. Demo walkthrough, two players

Start `tcpgame serve --time-limit 30` and `tcpgame connect`. `C` is the client, `S` the server.
The same game runs by itself with `python -m tests.support.sample_run`, which writes the log and
the graph to `out/sample/out`.

| # | Who | Type | What it shows |
| --- | --- | --- | --- |
| 1 | C | `0 0 100 10` | Case 1: normal exchange |
| 2 | S | `0 10 100 20` | |
| 3 | C | `10 20 100 10` | |
| 4 | S | `20 20 100 10` | |
| 5 | C | `20 30 100 10` | Case 2: the server now loses this packet |
| 6 | S | `30 20 100 5` | ack 20 again, duplicate 1 |
| 7 | C | `30 35 100 10` | |
| 8 | S | `35 20 100 5` | duplicate 2 |
| 9 | C | `40 40 100 10` | |
| 10 | S | `40 20 100 5` | duplicate 3 |
| 11 | C | `20 45 100 10` | Case 3: go back to byte 20 |
| 12 | S | `45 30 100 5` | |
| 13 | C | `30 50 100 10` | resend the next segment |
| 14 | S | `50 40 100 5` | |
| 15 | C | `40 55 100 10` | and the next |
| 16 | S | `55 50 100 5` | |
| 17 | C | `50 60 100 100` | Case 4: fill 100 bytes |
| 18 | S | `60 150 0 5` | window closed |
| 19 | S | wait 30 s | the server, who closed it, loses a point |
| 20 | C | `150 65 100 1` | zero window probe |
| 21 | S | `65 151 50 5` | window reopens at 50 |
| 22 | C | `151 70 100 30` | the client stays within 50 |
| 23 | S | `70 181 100 5` | |
| 24 | C | `181 75 60 10` | Case 5: window too small, impossible |
| 25 | S | `error` | caught, server +1 |
| 26 | C | `181 75 100 10` | sent again |
| 27 | S | `error` | wrong error, server -1 |
| 28 | S | `75 191 100 5` | |
| 29 | C | `999 80 100 10` | Case 6, scenario 2: impossible |
| 30 | S | `80 191 100 5` | server misses it |
| 31 | C | `error` | client reports its own, +1 |
| 32 | C | `191 85 100 10` | Scenario 3: impossible |
| 33 | S | `80 191 100 5` | missed |
| 34 | C | `201 85 100 10` | missed again, both -1 |
| 35 | C | `191 80 100 10` | the game goes on |
| 36 | S | `80 201 100 5` | |

The final score is server -2, client 0.

## 7. Demo walkthrough, against the machine

Start `tcpgame serve --player machine --no-traps --no-pretend --seed 1` and `tcpgame connect`.
With `--seed 1` the machine answers as below. You type only the client's lines.

| You type | Machine answers (`seq ack rwnd len`) | What it shows |
| --- | --- | --- |
| `0 0 100 10` | `0 10 92 19` | Case 1 |
| `10 0 100 10` | `19 20 84 9` | you pretend: duplicate 1 |
| `20 0 100 10` | `28 30 77 16` | duplicate 2 |
| `30 0 100 10` | `0 40 95 16` | Case 2: duplicate 3, the machine goes back to 0 |
| `40 16 100 10` | `16 50 97 7` | Case 3: it resends in order |
| `50 23 100 10` | `23 60 88 16` | |
| `60 39 100 10` | `39 70 78 13` | |
| `999 52 100 10` | `ERROR` | Case 5: machine +1 |
| `70 52 100 10` | `52 80 95 20` | |
| `error` | nothing | wrong error, you -1 |
| `80 72 80 10` | `72 90 85 15` | Case 4: your window shrinks by what you ack |
| `90 87 65 10` | `87 100 83 8` | |
| `100 95 57 10` | `95 110 91 4` | |
| `110 99 53 10` | `99 120 91 1` | |
| `120 100 52 10` | `100 130 81 1` | |
| `130 101 51 10` | `101 140 91 18` | |
| `140 119 33 10` | `119 150 81 13` | |
| `150 132 20 10` | `132 160 92 7` | |
| `160 139 13 10` | `139 170 95 12` | |
| `170 151 1 10` | `151 180 85 1` | |
| `180 152 0 10` | nothing | rwnd 0: the machine is blocked, you must move |
| `190 152 100 1` | a packet | the window reopens and the machine resumes |

In the live demo the instructor chooses the packets, so compute them with the table in section 4.

### The demo machine

The instructor's machine is simpler than the `--seed 1` one above: it takes every packet that
arrives in order, keeps `rwnd` at 100, and sends `min(longest length, free window)` bytes. With
a closed window it sends nothing. The longest length is given at your slot:

```
tcpgame serve --port 5000 --player machine --no-traps --no-pretend --max-length 10 --time-limit 10 --graph out/auto-server.png --log out/auto-server.log
tcpgame connect --port 5000 --graph out/auto-client.png --log out/auto-client.log
```

For the two-player pair use `--port 5001` and other file names, or both pairs overwrite each
other's graph and log. After a new `--max-length`, restart both auto programs. The machine's
answer to your `seq ack rwnd len` is then fixed: `seq` is its next byte, `ack` is your `seq + len`,
`rwnd` is 100 and `len` is `min(longest length, your ack + your rwnd - its seq)`.
When you close the window with `rwnd 0` it stays silent and you must move; you lose the point if
the 10 s pass.

## 8. Read the timeline graph

Time runs downwards between the client's line and the server's line.

| Look | Meaning |
| --- | --- |
| Blue arrow | Packet |
| Purple arrow | Duplicate ack |
| Orange arrow | Retransmission |
| Red arrow or cross | `ERROR` or timeout |
| Grey dashed arrow | Cancelled by a ruling |

## 9. Explain the code

| Folder in `source/tcpgame` | What it answers | Who explains it |
| --- | --- | --- |
| `protocol` | What may a side send? Which rule does a packet break? | Samed Can Canbeyli |
| `game` | Whose turn is it, and what does an `error` cost? | Boran Cem Göksu |
| `session`, `net`, `app` | How do two programs stay in agreement? | Başar Metin |
| `players`, `console`, `timeline` | The machine, the screen and the graph | Murat Kayra Pamukçu |
| `ports`, `tests` | Interfaces and proof | Mustafa Garip |

One move travels like this: keyboard, `HumanPlayer`, `ClientSession`, a `proposal` line on the
socket, `ServerSession`, `RulesReferee`, a `commit` line with a state digest, and the same
`RulesReferee` on the client. Then the screen, the log and the graph on both sides.

### Questions you may be asked

**Why three duplicate acks and not a timer?** The assignment forbids a retransmission timeout.
Three repeats mean later data keeps arriving while one segment is missing, as in TCP fast
retransmit.

**Why can the ack only stop at segment ends?** A receiver takes a segment whole or not at all.

**Why can the window not shrink when you pretend a loss?** Data you did not accept never entered
your buffer.

**How do both programs show the same score?** Only the server orders events. Both apply them to
the same referee, and each commit carries a SHA-256 of the state that the client compares.

**Why is the state never stored, only derived?** Cancelling packets then means using a shorter
history; there is nothing else to undo.

**Is the socket TCP?** Yes. The game's `seq` and `ack` are a simulation carried inside JSON
lines over a real TCP connection.

## 10. When something goes wrong

| You see | Do |
| --- | --- |
| `Error: cannot listen on ...` | Another program uses the port: add `--port 5001` to both |
| `Error: cannot connect to ...` | Start the server first, or check `--host` and `--port` |
| `It is not your turn; the line was ignored.` | Wait for `Your move` |
| `Stopped: the other program closed the connection` | The other side exited; start both again |
| No window with `--show-graph` | The graph is still saved under `out/` |
