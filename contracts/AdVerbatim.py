# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
from dataclasses import dataclass
import hashlib
import json


@allow_storage
@dataclass
class CueCampaign:
    campaign_id: str
    sponsor: str
    brand_name: str
    script_url: str
    state: str
    cue_count: u256
    required_count: u256
    episode_count: u256


@allow_storage
@dataclass
class CueRule:
    cue_key: str
    campaign_id: str
    cue_id: str
    phrase: str
    earliest_second: u256
    latest_second: u256
    required: bool
    ordinal: u256


@allow_storage
@dataclass
class EpisodeTape:
    episode_id: str
    campaign_id: str
    publisher: str
    duration_seconds: u256
    attempt: u256
    audio_url: str
    audio_sha256: str
    transcript: str
    transcript_sha256: str
    transcription_authority: str
    authority_key_fingerprint: str
    provider_job_id: str
    state: str
    media_verified: bool
    transcript_verified: bool
    accepted: bool
    invoice_ref: str


class AdVerbatim(gl.Contract):
    owner: str
    transcription_authority: str
    authority_label: str
    authority_key_fingerprint: str
    campaigns: TreeMap[str, CueCampaign]
    campaign_order: DynArray[str]
    cues: TreeMap[str, CueRule]
    cue_at: TreeMap[str, str]
    episodes: TreeMap[str, EpisodeTape]
    episode_order: DynArray[str]
    tape_versions: TreeMap[str, str]
    alignment_reports: TreeMap[str, str]
    invoice_gates: TreeMap[str, str]
    used_provider_jobs: TreeMap[str, bool]

    def __init__(self):
        sender = gl.message.sender_address
        try:
            actor = "0x" + bytes(sender.as_bytes).hex()
        except Exception:
            actor = "0x" + bytes(sender).hex()
        self.owner = actor
        self.transcription_authority = actor
        self.authority_label = "DEPLOYER_TRANSCRIPTION_AUTHORITY"
        self.authority_key_fingerprint = "unconfigured"

    def _actor(self) -> str:
        actor = gl.message.sender_address
        try:
            return "0x" + bytes(actor.as_bytes).hex()
        except Exception:
            return "0x" + bytes(actor).hex()

    def _sha256_bytes(self, value: bytes) -> str:
        return hashlib.sha256(value).hexdigest()

    def _sha256_text(self, value: str) -> str:
        return hashlib.sha256(value.encode("utf-8", "ignore")).hexdigest()

    def _valid_sha256(self, value: str) -> bool:
        digest = value.strip().lower()
        if len(digest) != 64:
            return False
        for character in digest:
            if character not in "0123456789abcdef":
                return False
        return True

    def _valid_address(self, value: str) -> bool:
        candidate = value.strip()
        if len(candidate) != 42 or not candidate.startswith("0x"):
            return False
        for character in candidate[2:]:
            if character.lower() not in "0123456789abcdef":
                return False
        return True

    def _campaign(self, campaign_id: str) -> CueCampaign:
        key = campaign_id.strip().lower()
        if key == "" or key not in self.campaigns:
            raise gl.vm.UserError("Unknown cue campaign")
        return self.campaigns[key]

    def _episode(self, episode_id: str) -> EpisodeTape:
        key = episode_id.strip().lower()
        if key == "" or key not in self.episodes:
            raise gl.vm.UserError("Unknown episode tape")
        return self.episodes[key]

    def _cue(self, campaign_id: str, cue_id: str) -> CueRule:
        key = campaign_id.strip().lower() + "::" + cue_id.strip().lower()
        if key not in self.cues:
            raise gl.vm.UserError("Unknown campaign cue")
        return self.cues[key]

    def _version_key(self, episode: EpisodeTape) -> str:
        return episode.episode_id + "::" + str(int(episode.attempt))

    def _store_version(self, episode: EpisodeTape) -> None:
        self.tape_versions[self._version_key(episode)] = json.dumps(
            {
                "audio_url": episode.audio_url,
                "audio_sha256": episode.audio_sha256,
                "transcript_sha256": episode.transcript_sha256,
                "transcription_authority": episode.transcription_authority,
                "authority_key_fingerprint": episode.authority_key_fingerprint,
                "provider_job_id": episode.provider_job_id,
            },
            separators=(",", ":"), sort_keys=True,
        )

    def _rules(self, campaign: CueCampaign) -> list:
        rules = []
        for slot in range(int(campaign.cue_count)):
            cue_id = self.cue_at[campaign.campaign_id + "::" + str(slot)]
            cue = self._cue(campaign.campaign_id, cue_id)
            rules.append({
                "cue_id": cue.cue_id,
                "phrase": cue.phrase,
                "earliest_second": int(cue.earliest_second),
                "latest_second": int(cue.latest_second),
                "required": cue.required,
                "ordinal": int(cue.ordinal),
            })
        return rules

    def _fetch_bound_media(self, episode: EpisodeTape) -> dict:
        response = gl.nondet.web.get(episode.audio_url)
        if int(response.status) < 200 or int(response.status) >= 300:
            raise gl.vm.UserError("Audio media fetch failed; retry is allowed")
        actual_sha256 = self._sha256_bytes(response.body)
        if actual_sha256 != episode.audio_sha256:
            raise gl.vm.UserError("Fetched audio does not match the immutable SHA-256")
        return {"audio_sha256": actual_sha256, "byte_length": len(response.body)}

    def _timestamp_before(self, transcript: str, phrase_position: int) -> int:
        opening = transcript.rfind("[", 0, phrase_position)
        if opening < 0:
            return -1
        closing = transcript.find("]", opening, phrase_position)
        if closing < 0:
            return -1
        token = transcript[opening + 1:closing].strip()
        try:
            if ":" in token:
                parts = token.split(":")
                if len(parts) == 2:
                    return int(parts[0]) * 60 + int(parts[1])
                if len(parts) == 3:
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            return int(token)
        except (TypeError, ValueError):
            return -1

    def _verbatim_alignment(self, episode: EpisodeTape, rules: list) -> dict:
        transcript_lower = episode.transcript.lower()
        matches = []
        search_from = 0
        for rule in rules:
            phrase = str(rule["phrase"]).strip().lower()
            position = transcript_lower.find(phrase, search_from)
            if position < 0:
                position = transcript_lower.find(phrase)
            if position >= 0:
                timestamp = self._timestamp_before(episode.transcript, position)
                if timestamp >= 0:
                    matches.append({
                        "cue_id": rule["cue_id"],
                        "timestamp_second": timestamp,
                        "observed_phrase": episode.transcript[position:position + len(phrase)],
                        "confidence_bps": 10000,
                    })
                    search_from = position + len(phrase)
        return {
            "matches": matches,
            "transcript_quality": "CLEAR" if len(episode.transcript) >= 10 else "UNUSABLE",
            "notes": "Exact verbatim phrases and timestamp windows were recomputed from the authority transcript.",
        }

    def _normalize_alignment(self, raw: object, campaign: CueCampaign, episode: EpisodeTape, media: dict) -> dict:
        matches = []
        if isinstance(raw, dict) and isinstance(raw.get("matches", []), list):
            for proposed in raw.get("matches", [])[:80]:
                if not isinstance(proposed, dict):
                    continue
                cue_id = str(proposed.get("cue_id", "")).strip().lower()
                if campaign.campaign_id + "::" + cue_id not in self.cues:
                    continue
                try:
                    timestamp = max(0, min(int(episode.duration_seconds), int(proposed.get("timestamp_second", 0))))
                    confidence = max(0, min(10000, int(proposed.get("confidence_bps", 0))))
                except (TypeError, ValueError):
                    continue
                matches.append({
                    "cue_id": cue_id,
                    "timestamp_second": timestamp,
                    "observed_phrase": str(proposed.get("observed_phrase", "")).strip()[:300],
                    "confidence_bps": confidence,
                })

        accepted = True
        failure_cue = ""
        last_timestamp = -1
        matched_ids = []
        cue_decisions = []
        for slot in range(int(campaign.cue_count)):
            cue_id = self.cue_at[campaign.campaign_id + "::" + str(slot)]
            rule = self._cue(campaign.campaign_id, cue_id)
            found = None
            for match in matches:
                if match["cue_id"] == cue_id and cue_id not in matched_ids:
                    found = match
                    break
            present = found is not None
            in_window = False
            ordered = False
            if found is not None:
                timestamp = int(found["timestamp_second"])
                in_window = timestamp >= int(rule.earliest_second) and timestamp <= int(rule.latest_second)
                ordered = timestamp >= last_timestamp
                if in_window and ordered:
                    matched_ids.append(cue_id)
                    last_timestamp = timestamp
            passes = present and in_window and ordered
            cue_decisions.append({
                "cue_id": cue_id,
                "required": rule.required,
                "present": present,
                "in_window": in_window,
                "ordered": ordered,
                "passes": passes,
            })
            if rule.required and not passes and accepted:
                accepted = False
                failure_cue = cue_id

        quality = "UNUSABLE"
        notes = "No stable transcript alignment was produced."
        if isinstance(raw, dict):
            quality = str(raw.get("transcript_quality", "UNUSABLE")).strip().upper()
            notes = str(raw.get("notes", "")).strip()[:1200] or notes
        if quality not in ["CLEAR", "PARTIAL", "UNUSABLE"]:
            quality = "UNUSABLE"
        if quality == "UNUSABLE":
            accepted = False
            if failure_cue == "":
                failure_cue = "transcript"
        decision_signature = "|".join(
            decision["cue_id"]
            + ":"
            + ("required" if decision["required"] else "optional")
            + ":"
            + ("pass" if decision["passes"] else "fail")
            for decision in cue_decisions
        )
        return {
            "accepted": accepted,
            "failure_cue": failure_cue,
            "matched_ids": matched_ids,
            "cue_decisions": cue_decisions,
            "decision_signature": decision_signature,
            "matches": matches,
            "transcript_quality": quality,
            "media_sha256": media["audio_sha256"],
            "media_byte_length": media["byte_length"],
            "transcript_sha256": episode.transcript_sha256,
            "transcription_authority": episode.transcription_authority,
            "authority_key_fingerprint": episode.authority_key_fingerprint,
            "provider_job_id": episode.provider_job_id,
            "binding_verified": True,
            "notes": notes,
        }

    @gl.public.write
    def configure_transcription_authority(self, authority: str, authority_label: str, authority_key_fingerprint: str) -> None:
        if self._actor() != self.owner:
            raise gl.vm.UserError("Only the contract owner may configure authority")
        target = authority.strip().lower()
        label = authority_label.strip()
        fingerprint = authority_key_fingerprint.strip().lower()
        if not self._valid_address(target):
            raise gl.vm.UserError("Transcription authority address is invalid")
        if len(label) < 3 or len(label) > 100:
            raise gl.vm.UserError("Authority label must contain 3 to 100 characters")
        if not self._valid_sha256(fingerprint):
            raise gl.vm.UserError("Authority key fingerprint must be SHA-256")
        self.transcription_authority = target
        self.authority_label = label
        self.authority_key_fingerprint = fingerprint

    @gl.public.write
    def author_cue_campaign(self, campaign_id: str, brand_name: str, script_url: str) -> None:
        key = campaign_id.strip().lower()
        brand = brand_name.strip()
        if len(key) < 3 or len(key) > 64 or key in self.campaigns:
            raise gl.vm.UserError("Campaign ID is invalid or already used")
        if len(brand) < 2 or len(brand) > 100:
            raise gl.vm.UserError("Brand name must contain 2 to 100 characters")
        if not script_url.startswith("https://"):
            raise gl.vm.UserError("Master script URL must use HTTPS")
        self.campaigns[key] = CueCampaign(key, self._actor(), brand, script_url, "DRAFT", u256(0), u256(0), u256(0))
        self.campaign_order.append(key)

    @gl.public.write
    def append_cue_rule(self, campaign_id: str, cue_id: str, phrase: str, earliest_second: u256, latest_second: u256, required: bool) -> None:
        campaign = self._campaign(campaign_id)
        if campaign.sponsor != self._actor() or campaign.state != "DRAFT":
            raise gl.vm.UserError("Only the sponsor may extend a draft automaton")
        cue = cue_id.strip().lower()
        cue_key = campaign.campaign_id + "::" + cue
        wording = phrase.strip()
        if len(cue) < 2 or len(cue) > 48 or cue_key in self.cues:
            raise gl.vm.UserError("Cue ID is invalid or already used")
        if len(wording) < 2 or len(wording) > 300:
            raise gl.vm.UserError("Cue phrase must contain 2 to 300 characters")
        if latest_second <= earliest_second:
            raise gl.vm.UserError("Cue window must have positive duration")
        self.cues[cue_key] = CueRule(cue_key, campaign.campaign_id, cue, wording, earliest_second, latest_second, required, campaign.cue_count)
        self.cue_at[campaign.campaign_id + "::" + str(int(campaign.cue_count))] = cue
        campaign.cue_count += u256(1)
        if required:
            campaign.required_count += u256(1)
        self.campaigns[campaign.campaign_id] = campaign

    @gl.public.write
    def seal_cue_automaton(self, campaign_id: str) -> None:
        campaign = self._campaign(campaign_id)
        if campaign.sponsor != self._actor() or campaign.state != "DRAFT":
            raise gl.vm.UserError("Only the sponsor may seal a draft automaton")
        if int(campaign.required_count) == 0:
            raise gl.vm.UserError("At least one required cue is needed")
        campaign.state = "RUNNING"
        self.campaigns[campaign.campaign_id] = campaign

    @gl.public.write
    def publish_episode_tape(self, episode_id: str, campaign_id: str, duration_seconds: u256, audio_url: str, audio_sha256: str) -> None:
        campaign = self._campaign(campaign_id)
        key = episode_id.strip().lower()
        digest = audio_sha256.strip().lower()
        if campaign.state != "RUNNING":
            raise gl.vm.UserError("Campaign automaton is not running")
        if len(key) < 3 or len(key) > 64 or key in self.episodes:
            raise gl.vm.UserError("Episode ID is invalid or already used")
        if int(duration_seconds) == 0:
            raise gl.vm.UserError("Episode duration must be positive")
        if not audio_url.startswith("https://"):
            raise gl.vm.UserError("Audio URL must use HTTPS")
        if not self._valid_sha256(digest):
            raise gl.vm.UserError("Audio SHA-256 is invalid")
        self.episodes[key] = EpisodeTape(key, campaign.campaign_id, self._actor(), duration_seconds, u256(1), audio_url, digest, "", "", "", "", "", "AWAITING_TRANSCRIPT_AUTHORITY", False, False, False, "")
        episode = self.episodes[key]
        self.episode_order.append(key)
        self._store_version(episode)
        campaign.episode_count += u256(1)
        self.campaigns[campaign.campaign_id] = campaign

    @gl.public.write
    def attest_audio_transcript(self, episode_id: str, audio_sha256: str, transcript: str, transcript_sha256: str, provider_job_id: str) -> None:
        episode = self._episode(episode_id)
        if self._actor() != self.transcription_authority:
            raise gl.vm.UserError("Only the configured transcription authority may attest")
        if self._actor() == episode.publisher:
            raise gl.vm.UserError("Publisher and transcription authority must be distinct")
        if episode.state != "AWAITING_TRANSCRIPT_AUTHORITY":
            raise gl.vm.UserError("Episode is not awaiting authority transcription")
        media_digest = audio_sha256.strip().lower()
        transcript_value = transcript.strip()
        transcript_digest = transcript_sha256.strip().lower()
        job_id = provider_job_id.strip()
        if media_digest != episode.audio_sha256:
            raise gl.vm.UserError("Authority attestation is bound to another audio hash")
        if len(transcript_value) < 10 or len(transcript_value) > 20000:
            raise gl.vm.UserError("Authority transcript must contain 10 to 20000 characters")
        if not self._valid_sha256(transcript_digest) or self._sha256_text(transcript_value) != transcript_digest:
            raise gl.vm.UserError("Authority transcript does not match its SHA-256")
        if len(job_id) < 6 or len(job_id) > 100 or job_id in self.used_provider_jobs:
            raise gl.vm.UserError("Provider job ID is invalid or already used")
        if not self._valid_sha256(self.authority_key_fingerprint):
            raise gl.vm.UserError("Transcription authority key is not configured")
        self.used_provider_jobs[job_id] = True
        episode.transcript = transcript_value
        episode.transcript_sha256 = transcript_digest
        episode.transcription_authority = self.transcription_authority
        episode.authority_key_fingerprint = self.authority_key_fingerprint
        episode.provider_job_id = job_id
        episode.state = "ALIGNMENT_READY"
        self.episodes[episode.episode_id] = episode
        self._store_version(episode)

    @gl.public.write
    def run_cue_automaton(self, episode_id: str) -> None:
        episode = self._episode(episode_id)
        campaign = self._campaign(episode.campaign_id)
        if episode.state != "ALIGNMENT_READY":
            raise gl.vm.UserError("Episode is not ready for cue alignment")
        if episode.transcription_authority != self.transcription_authority:
            raise gl.vm.UserError("Episode transcript authority is no longer trusted")
        rules = self._rules(campaign)

        def produce():
            media = self._fetch_bound_media(episode)
            answer = self._verbatim_alignment(episode, rules)
            return self._normalize_alignment(answer, campaign, episode, media)
        report = gl.eq_principle.strict_eq(produce)
        report_key = self._version_key(episode)
        self.alignment_reports[report_key] = json.dumps(report, separators=(",", ":"), sort_keys=True)
        episode.media_verified = bool(report["binding_verified"])
        episode.transcript_verified = report["transcript_sha256"] == episode.transcript_sha256 and report["transcription_authority"] == episode.transcription_authority
        episode.accepted = bool(report["accepted"]) and episode.media_verified and episode.transcript_verified
        episode.state = "ACCEPT" if episode.accepted else "MAKEGOOD"
        self.episodes[episode.episode_id] = episode

    @gl.public.write
    def queue_makegood_tape(self, episode_id: str, audio_url: str, audio_sha256: str) -> None:
        episode = self._episode(episode_id)
        if episode.publisher != self._actor() or episode.state != "MAKEGOOD":
            raise gl.vm.UserError("Only the publisher may replace a rejected tape")
        digest = audio_sha256.strip().lower()
        if not audio_url.startswith("https://") or not self._valid_sha256(digest):
            raise gl.vm.UserError("Replacement audio URL or SHA-256 is invalid")
        episode.attempt += u256(1)
        episode.audio_url = audio_url
        episode.audio_sha256 = digest
        episode.transcript = ""
        episode.transcript_sha256 = ""
        episode.transcription_authority = ""
        episode.authority_key_fingerprint = ""
        episode.provider_job_id = ""
        episode.state = "AWAITING_TRANSCRIPT_AUTHORITY"
        episode.media_verified = False
        episode.transcript_verified = False
        episode.accepted = False
        self.episodes[episode.episode_id] = episode
        self._store_version(episode)

    @gl.public.write
    def release_invoice_gate(self, episode_id: str, invoice_ref: str) -> None:
        episode = self._episode(episode_id)
        campaign = self._campaign(episode.campaign_id)
        if campaign.sponsor != self._actor() or episode.state != "ACCEPT":
            raise gl.vm.UserError("Only the sponsor may release an accepted invoice")
        if not episode.media_verified or not episode.transcript_verified:
            raise gl.vm.UserError("Verified audio and authority transcript are required")
        reference = invoice_ref.strip()
        if len(reference) < 3 or len(reference) > 100:
            raise gl.vm.UserError("Invoice reference is invalid")
        episode.invoice_ref = reference
        episode.state = "INVOICE_RELEASED"
        self.invoice_gates[episode.episode_id] = json.dumps({
            "episode_id": episode.episode_id,
            "invoice_ref": reference,
            "attempt": int(episode.attempt),
            "audio_sha256": episode.audio_sha256,
            "transcript_sha256": episode.transcript_sha256,
            "transcription_authority": episode.transcription_authority,
            "provider_job_id": episode.provider_job_id,
        }, separators=(",", ":"), sort_keys=True)
        self.episodes[episode.episode_id] = episode

    @gl.public.view
    def read_transcription_authority(self) -> dict:
        return {"owner": self.owner, "authority": self.transcription_authority, "label": self.authority_label, "key_fingerprint": self.authority_key_fingerprint}

    @gl.public.view
    def read_cue_automaton(self, campaign_id: str) -> dict:
        campaign = self._campaign(campaign_id)
        return {"campaign_id": campaign.campaign_id, "brand_name": campaign.brand_name, "state": campaign.state, "rules": self._rules(campaign)}

    @gl.public.view
    def read_episode_alignment(self, episode_id: str) -> dict:
        episode = self._episode(episode_id)
        report_key = self._version_key(episode)
        return {
            "episode_id": episode.episode_id,
            "campaign_id": episode.campaign_id,
            "publisher": episode.publisher,
            "duration_seconds": int(episode.duration_seconds),
            "attempt": int(episode.attempt),
            "audio_url": episode.audio_url,
            "audio_sha256": episode.audio_sha256,
            "transcript_sha256": episode.transcript_sha256,
            "transcription_authority": episode.transcription_authority,
            "authority_key_fingerprint": episode.authority_key_fingerprint,
            "provider_job_id": episode.provider_job_id,
            "state": episode.state,
            "media_verified": episode.media_verified,
            "transcript_verified": episode.transcript_verified,
            "accepted": episode.accepted,
            "invoice_ref": episode.invoice_ref,
            "report": json.loads(self.alignment_reports[report_key]) if report_key in self.alignment_reports else None,
        }

    @gl.public.view
    def read_tape_history(self, episode_id: str) -> list:
        episode = self._episode(episode_id)
        versions = []
        for attempt in range(1, int(episode.attempt) + 1):
            key = episode.episode_id + "::" + str(attempt)
            versions.append({
                "attempt": attempt,
                "tape": json.loads(self.tape_versions[key]),
                "alignment": json.loads(self.alignment_reports[key]) if key in self.alignment_reports else None,
            })
        return versions

    @gl.public.view
    def read_invoice_gate(self, episode_id: str) -> dict:
        episode = self._episode(episode_id)
        return json.loads(self.invoice_gates[episode.episode_id]) if episode.episode_id in self.invoice_gates else {"episode_id": episode.episode_id, "invoice_ref": "", "attempt": int(episode.attempt), "state": episode.state}
