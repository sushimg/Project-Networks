# Questions to the instructor

Each question names what the repository assumes until it is answered. When an answer arrives,
write it into the topic named and delete the question here.

## Grading and dates

1. **Which grading holds?** The project document gives 10 points for each case, 110 in total. The
   slides give 9 points for case 1, 8 for the others, and 20 for the timeline graph.
   *Assumed:* the graph is graded work of its own. *Topic:* INTEGRATION.
2. **When and where is the Week 14 demo**, and when is the report due?
   *Assumed:* nothing. *Topic:* INTEGRATION.

## rwnd = 0

3. **Who is penalised when the window is closed?** *Assumed:* the side that advertised rwnd 0 must
   send the window update and loses the point if it does not. *Topic:* GAME_RULES.
4. **May the blocked side send a one byte zero window probe?** *Assumed:* yes, it is valid, but
   the blocked side is not obliged to. *Topic:* GAME_RULES.

## Validity

5. **Is an ack of part of a segment impossible?** For example, 10 bytes arrive and 4 are
   acknowledged. *Assumed:* impossible; a receiver takes a segment whole or not at all.
   *Topic:* PROTOCOL.
6. **When a side pretends a packet was lost, may its rwnd still shrink by that packet's length?**
   *Assumed:* no; only newly acknowledged data closes the window. *Topic:* PROTOCOL.

## Turns and errors

7. **Who sends the first packet?** *Assumed:* the client. *Topic:* GAME_RULES.
8. **An impossible packet closes the receiver's window and the receiver stays silent. Does the
   error stay pending while the sender sends window updates?** *Assumed:* yes, until the receiver
   sends a packet or declares ERROR. *Topic:* GAME_RULES.

## Zero window probe

9. **The receiver refuses a probe byte and keeps rwnd 0. May the sender probe with the same `seq`
   again?** Real TCP does, but no three duplicate acks have arrived.
   *Assumed:* no; the probe byte counts as sent, so the next packet starts one byte later.
   *Topic:* PROTOCOL.
