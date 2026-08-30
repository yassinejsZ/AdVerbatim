# AdVerbatim

AdVerbatim is an authenticated podcast sponsorship aircheck on GenLayer. It proves that the immutable episode media and the transcript used for cue evaluation belong to the same tape before an invoice can be released.

Live app: https://yassinejsz.github.io/AdVerbatim/

Operational console: https://yassinejsz.github.io/AdVerbatim/app/

## The aircheck model

The sponsor authors an ordered cue automaton. Every cue has an exact phrase, an ordinal, a required flag, and an allowed time window. Once sealed, those rules cannot be changed for the campaign.

The publisher then registers an episode using an HTTPS media URL and the SHA-256 of the media bytes. It does **not** submit the transcript used for settlement. A separately configured transcription authority binds an audio-derived transcript to:

- the same episode and audio SHA-256;
- the authority's on-chain wallet and key fingerprint;
- the transcript SHA-256;
- a unique provider job ID that cannot be replayed.

The contract prevents the publisher from self-attesting its transcript.

## What validators verify

`run_cue_automaton` fetches the pinned media itself. Validators recompute the media SHA-256 and reject any changed, unavailable, or substituted recording. They then deterministically reconstruct every exact cue, timestamp, order check, and time-window decision from the authority transcript under strict consensus.

Only a tape with both `media_verified` and `transcript_verified` can reach `ACCEPT`. A sponsor cannot release the invoice earlier. Failed evidence fetches revert without changing state, while a failed cue result enters `MAKEGOOD` and requires a new immutable media version plus a fresh authority attestation.

## Contract lifecycle

1. `configure_transcription_authority` — owner registers the independent authority wallet and key fingerprint.
2. `author_cue_campaign` — sponsor opens the campaign.
3. `append_cue_rule` — sponsor adds ordered verbatim requirements.
4. `seal_cue_automaton` — sponsor freezes the rules.
5. `publish_episode_tape` — publisher pins media URL and SHA-256.
6. `attest_audio_transcript` — authority binds an audio-derived transcript and unique job.
7. `run_cue_automaton` — validators fetch, hash, and recompute the complete cue result.
8. `queue_makegood_tape` — publisher versions a failed tape without overwriting history.
9. `release_invoice_gate` — sponsor releases only a fully verified tape.

Five views expose the authority, campaign rules, episode proof, version history, and final invoice gate.

## Application

The `/app` console exposes all contract writes and views through a standard RainbowKit/wagmi wallet. The connected wallet provider is bridged to the `genlayer-js` write client, and the UI waits for `FINALIZED / MAJORITY_AGREE` before reporting success.

```powershell
npm install
npm run typecheck
npm test
npm run build
npm run dev
```

The production build is exported for GitHub Pages.

## Contract validation

```powershell
python -m pip install -r requirements.txt
genvm-lint check contracts/AdVerbatim.py --json
python -m pytest tests/direct -q
```

No private key is stored in this repository. StudioNet lifecycle evidence is kept outside the public repository.

## Verified StudioNet deployment

- Contract: `0x1682b9810Ac63d3aa7266A6f824B9Ba2BA6924F3`
- Contract SHA-256: `cb5b0b83c952baec0af6491d3b6a55784a03cc8efc6453eafe6f84e108c33247`
- Smoke campaign: `aircheck-mtaw6eqo`
- Smoke episode: `episode-mtaw6eqo`
- Result: 9 writes completed with `FINALIZED / MAJORITY_AGREE / SUCCESS`
- Final state: `INVOICE_RELEASED`

Explorer: [StudioNet contract](https://explorer-studio.genlayer.com/address/0x1682b9810Ac63d3aa7266A6f824B9Ba2BA6924F3)
