# AdVerbatim

AdVerbatim answers one broadcast question: did the published episode deliver every required sponsor cue, in order and inside its contracted time window?

## Author the automaton

A campaign begins as an ordered cue program. Each rule fixes its phrase, ordinal, time window, and required flag. Sealing the automaton closes campaign editing before any episode tape is evaluated.

## Run the tape

Producers publish versioned audio and transcript sources. GenLayer locates candidate cue timestamps; the contract checks uniqueness, ordering, and window bounds. A failed tape moves to `MAKEGOOD`, and a replacement appends a new version instead of overwriting the first aircheck. Only an `ACCEPT` result can open the invoice gate.

This broadcast machine has **10 public methods: 7 writes and 3 reads**: campaign authoring, cue append, sealing, tape publication, automaton execution, makegood queueing, invoice release, and dedicated reads for the automaton, episode alignment, and tape history.

## Airwave console

`/` is the broadcast-led landing experience. `/app` is a transport surface with cue rules, tape versions, alignment results, invoice state, and wallet-signed actions. Play controls affect local inspection only; they never impersonate an on-chain transition. Clicking the studio identity returns home.

## Signal report

The Studionet smoke campaign `smoke-campaign-ms9nwyo4` authored and sealed its cue program through three finalized transactions, ending in `RUNNING`. Source tests reject generic operation menus, duplicate pages, insecure credentials, and writes that do not reach `FINALIZED / MAJORITY_AGREE`.

```powershell
npm install
npm run typecheck
npm test
npm run test:studionet
npm run build
npm run dev
```

Tune the local console at `http://localhost:4414/`.

## Studionet aircheck

- Contract `0x00A141cE072c19D94D4bE9a42C681F711080484D`
- Dedicated network wallet `0x6c2C95CA3B34d3341414575040A38835C049dbf7`
- Deployment ticket `0x9da6929c9011c3a7fc0b1d5d539f4400ea5b1fa5d6969c8411e48dc37add4186`
- Contract SHA-256 `bad7341bbc82fce196351564318e7dd01898782c821556387bcbeae0e323e030`
- Chain `61999`, GenLayer Studionet
- Manifest `smoke_verified`
