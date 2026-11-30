# Glossary

| Term | Meaning |
| --- | --- |
| Packet | `seq`, `ack`, `rwnd`, `length` |
| History | The packets in force, in order; cancelled ones are removed |
| Impossible packet | One that breaks a validity rule |
| Suspect | The first impossible packet not yet resolved |
| Obliged | The side that loses a point when the response time expires |
| Blocked | No new data fits into the peer's advertised window |
| Duplicate ack | The same ack value received again in a row |
| Go-Back-N | After three duplicates, resend everything from the missing byte |
| Commit | An event the server has ordered |
