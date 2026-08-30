export type FieldType = "str" | "u256" | "bool";
export type FieldSpec = { name: string; label: string; type: FieldType };
export type WriteAction = { name: string; label: string; description: string; fields: readonly FieldSpec[] };
export type ReadAction = { name: string; label: string; fields: readonly FieldSpec[] };

export const appSpec = {
  "brand": "AdVerbatim",
  "kicker": "Broadcast cue compliance",
  "headline": "The contract is heard in every cue.",
  "description": "Anchor immutable episode media, bind an independent authority transcript to its SHA-256, and let GenLayer verify every cue before an invoice can pass.",
  "workspace": "Aircheck console",
  "workspaceCopy": "Move from campaign script to timed cue automaton, episode alignment, makegood tape, and invoice release.",
  "primary": "Tune the console",
  "reference": "Orbital Frequency broadcast system",
  "design": "broadcast frequency stage",
  "mediaType": "video",
  "media": "/reference/orbital-frequency.mp4",
  "mediaAlt": "Animated frequency control field",
  "steps": [
    [
      "SCRIPT",
      "Author cue rules",
      "Set exact phrases, timing windows, and required reads."
    ],
    [
      "TAPE",
      "Run the aircheck",
      "Pin immutable audio and obtain an independent authority transcript."
    ],
    [
      "GATE",
      "Release the invoice",
      "Queue a makegood or unlock billing from the result."
    ]
  ],
  "stats": [
    [
      "9",
      "broadcast writes"
    ],
    [
      "Timed",
      "cue windows"
    ],
    [
      "AI",
      "audio alignment"
    ]
  ]
} as const;

export const writeActions = [
  {
    "name": "configure_transcription_authority",
    "label": "Configure authority",
    "description": "Set the independent wallet and key fingerprint allowed to attest audio-derived transcripts.",
    "fields": [
      { "name": "authority", "label": "Authority wallet", "type": "str" },
      { "name": "authority_label", "label": "Authority name", "type": "str" },
      { "name": "authority_key_fingerprint", "label": "Authority key SHA-256", "type": "str" }
    ]
  },
  {
    "name": "author_cue_campaign",
    "label": "Author campaign",
    "description": "Open a sponsor campaign from its approved script.",
    "fields": [
      {
        "name": "campaign_id",
        "label": "Campaign ID",
        "type": "str"
      },
      {
        "name": "brand_name",
        "label": "Brand name",
        "type": "str"
      },
      {
        "name": "script_url",
        "label": "Approved script URL",
        "type": "str"
      }
    ]
  },
  {
    "name": "append_cue_rule",
    "label": "Append cue rule",
    "description": "Define a phrase and its valid broadcast window.",
    "fields": [
      {
        "name": "campaign_id",
        "label": "Campaign ID",
        "type": "str"
      },
      {
        "name": "cue_id",
        "label": "Cue ID",
        "type": "str"
      },
      {
        "name": "phrase",
        "label": "Required phrase",
        "type": "str"
      },
      {
        "name": "earliest_second",
        "label": "Earliest second",
        "type": "u256"
      },
      {
        "name": "latest_second",
        "label": "Latest second",
        "type": "u256"
      },
      {
        "name": "required",
        "label": "Required cue",
        "type": "bool"
      }
    ]
  },
  {
    "name": "seal_cue_automaton",
    "label": "Seal cue automaton",
    "description": "Freeze the campaign's timed cue rules.",
    "fields": [
      {
        "name": "campaign_id",
        "label": "Campaign ID",
        "type": "str"
      }
    ]
  },
  {
    "name": "publish_episode_tape",
    "label": "Publish episode tape",
    "description": "Anchor the immutable episode audio before any transcript is accepted.",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      },
      {
        "name": "campaign_id",
        "label": "Campaign ID",
        "type": "str"
      },
      {
        "name": "duration_seconds",
        "label": "Duration seconds",
        "type": "u256"
      },
      {
        "name": "audio_url",
        "label": "Audio URL",
        "type": "str"
      },
      {
        "name": "audio_sha256",
        "label": "Audio SHA-256",
        "type": "str"
      }
    ]
  },
  {
    "name": "attest_audio_transcript",
    "label": "Attest transcript",
    "description": "Authority-only binding of an audio-derived transcript to the pinned media hash.",
    "fields": [
      { "name": "episode_id", "label": "Episode ID", "type": "str" },
      { "name": "audio_sha256", "label": "Audio SHA-256", "type": "str" },
      { "name": "transcript", "label": "Authority transcript", "type": "str" },
      { "name": "transcript_sha256", "label": "Transcript SHA-256", "type": "str" },
      { "name": "provider_job_id", "label": "Provider job ID", "type": "str" }
    ]
  },
  {
    "name": "run_cue_automaton",
    "label": "Run aircheck",
    "description": "Ask validators to align the tape to cue rules.",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      }
    ]
  },
  {
    "name": "queue_makegood_tape",
    "label": "Queue makegood",
    "description": "Replace a failed tape with corrected media.",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      },
      {
        "name": "audio_url",
        "label": "Corrected audio URL",
        "type": "str"
      },
      {
        "name": "audio_sha256",
        "label": "Corrected audio SHA-256",
        "type": "str"
      }
    ]
  },
  {
    "name": "release_invoice_gate",
    "label": "Release invoice",
    "description": "Unlock billing with an invoice reference.",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      },
      {
        "name": "invoice_ref",
        "label": "Invoice reference",
        "type": "str"
      }
    ]
  }
] as const satisfies readonly WriteAction[];
export const readActions = [
  {
    "name": "read_transcription_authority",
    "label": "Transcription authority",
    "fields": []
  },
  {
    "name": "read_cue_automaton",
    "label": "Cue automaton",
    "fields": [
      {
        "name": "campaign_id",
        "label": "Campaign ID",
        "type": "str"
      }
    ]
  },
  {
    "name": "read_episode_alignment",
    "label": "Episode alignment",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      }
    ]
  },
  {
    "name": "read_tape_history",
    "label": "Tape history",
    "fields": [
      {
        "name": "episode_id",
        "label": "Episode ID",
        "type": "str"
      }
    ]
  },
  {
    "name": "read_invoice_gate",
    "label": "Invoice gate proof",
    "fields": [
      { "name": "episode_id", "label": "Episode ID", "type": "str" }
    ]
  }
] as const satisfies readonly ReadAction[];
