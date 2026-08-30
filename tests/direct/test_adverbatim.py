import hashlib
import json
from pathlib import Path


CONTRACT = str(Path(__file__).resolve().parents[2] / "contracts" / "AdVerbatim.py")
AUDIO = "immutable-audio-bytes-v1"
AUDIO_2 = "immutable-audio-bytes-v2"
TRANSCRIPT = "[00:12] Northstar keeps teams moving. [00:28] Terms apply."
KEY_FP = hashlib.sha256(b"independent-transcriber-key").hexdigest()


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def addr(value) -> str:
    return "0x" + bytes(value).hex()


def deploy_ready(direct_vm, direct_deploy, sponsor, publisher):
    direct_vm.sender = sponsor
    contract = direct_deploy(CONTRACT)
    contract.configure_transcription_authority(
        addr(sponsor), "Independent Aircheck Authority", KEY_FP
    )
    contract.author_cue_campaign(
        "launch-read", "Northstar", "https://evidence.example/master-script"
    )
    contract.append_cue_rule(
        "launch-read", "identity", "Northstar keeps teams moving", 5, 20, True
    )
    contract.append_cue_rule(
        "launch-read", "disclosure", "Terms apply", 21, 35, True
    )
    contract.seal_cue_automaton("launch-read")
    direct_vm.sender = publisher
    contract.publish_episode_tape(
        "episode-44",
        "launch-read",
        60,
        "https://media.example/episode-44.wav",
        sha(AUDIO),
    )
    return contract


def attest(direct_vm, contract, authority, episode_id="episode-44", job="job-aircheck-44", transcript=TRANSCRIPT, audio_sha=None):
    direct_vm.sender = authority
    contract.attest_audio_transcript(
        episode_id,
        audio_sha or sha(AUDIO),
        transcript,
        sha(transcript),
        job,
    )


def mock_accept(direct_vm, audio=AUDIO):
    direct_vm.mock_web(
        r".*episode-44\.wav.*", {"status": 200, "body": audio}
    )
    direct_vm.mock_web(
        r".*master-script.*",
        {"status": 200, "body": "Identity cue followed by Terms apply disclosure."},
    )
    direct_vm.mock_llm(
        r".*broadcast cue aligner.*",
        json.dumps(
            {
                "matches": [
                    {
                        "cue_id": "identity",
                        "timestamp_second": 12,
                        "observed_phrase": "Northstar keeps teams moving",
                        "confidence_bps": 9800,
                    },
                    {
                        "cue_id": "disclosure",
                        "timestamp_second": 28,
                        "observed_phrase": "Terms apply",
                        "confidence_bps": 9900,
                    },
                ],
                "transcript_quality": "CLEAR",
                "notes": "Both authority-derived cues are ordered and in bounds.",
            }
        ),
    )


def test_verified_audio_and_authority_transcript_release_invoice(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    attest(direct_vm, contract, direct_alice)
    mock_accept(direct_vm)
    contract.run_cue_automaton("episode-44")
    contract.release_invoice_gate("episode-44", "INV-44")

    result = contract.read_episode_alignment("episode-44")
    gate = contract.read_invoice_gate("episode-44")
    assert result["state"] == "INVOICE_RELEASED"
    assert result["media_verified"] is True
    assert result["transcript_verified"] is True
    assert result["report"]["binding_verified"] is True
    assert result["report"]["matched_ids"] == ["identity", "disclosure"]
    assert gate["audio_sha256"] == sha(AUDIO)
    assert gate["transcript_sha256"] == sha(TRANSCRIPT)


def test_publisher_cannot_self_attest_transcript(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("Only the configured transcription authority may attest"):
        contract.attest_audio_transcript(
            "episode-44", sha(AUDIO), TRANSCRIPT, sha(TRANSCRIPT), "job-forged-44"
        )


def test_authority_attestation_must_match_audio_and_transcript_hashes(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("Authority attestation is bound to another audio hash"):
        contract.attest_audio_transcript(
            "episode-44", sha(AUDIO_2), TRANSCRIPT, sha(TRANSCRIPT), "job-wrong-audio"
        )
    with direct_vm.expect_revert("Authority transcript does not match its SHA-256"):
        contract.attest_audio_transcript(
            "episode-44", sha(AUDIO), TRANSCRIPT, sha("different"), "job-wrong-text"
        )


def test_fetched_media_hash_mismatch_is_retryable_and_gate_stays_closed(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    attest(direct_vm, contract, direct_alice)
    mock_accept(direct_vm, AUDIO_2)
    with direct_vm.expect_revert("Fetched audio does not match the immutable SHA-256"):
        contract.run_cue_automaton("episode-44")
    result = contract.read_episode_alignment("episode-44")
    assert result["state"] == "ALIGNMENT_READY"
    assert result["media_verified"] is False
    assert contract.read_invoice_gate("episode-44")["invoice_ref"] == ""


def test_invoice_cannot_release_before_verified_alignment(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("Only the sponsor may release an accepted invoice"):
        contract.release_invoice_gate("episode-44", "INV-EARLY")


def test_provider_job_cannot_be_replayed(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    attest(direct_vm, contract, direct_alice, job="job-unique-44")
    direct_vm.sender = direct_charlie
    contract.publish_episode_tape(
        "episode-45", "launch-read", 60,
        "https://media.example/episode-45.wav", sha(AUDIO)
    )
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("Provider job ID is invalid or already used"):
        contract.attest_audio_transcript(
            "episode-45", sha(AUDIO), TRANSCRIPT, sha(TRANSCRIPT), "job-unique-44"
        )


def test_out_of_window_result_requires_fresh_makegood_and_attestation(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    contract = deploy_ready(direct_vm, direct_deploy, direct_alice, direct_bob)
    attest(
        direct_vm,
        contract,
        direct_alice,
        transcript="[00:49] Northstar keeps teams moving without the required disclosure.",
    )
    direct_vm.mock_web(r".*episode-44\.wav.*", {"status": 200, "body": AUDIO})
    contract.run_cue_automaton("episode-44")
    assert contract.read_episode_alignment("episode-44")["state"] == "MAKEGOOD"

    direct_vm.sender = direct_bob
    contract.queue_makegood_tape(
        "episode-44", "https://media.example/episode-44-v2.wav", sha(AUDIO_2)
    )
    result = contract.read_episode_alignment("episode-44")
    history = contract.read_tape_history("episode-44")
    assert result["attempt"] == 2
    assert result["state"] == "AWAITING_TRANSCRIPT_AUTHORITY"
    assert result["transcript_sha256"] == ""
    assert len(history) == 2
    assert history[0]["tape"]["audio_sha256"] == sha(AUDIO)
    assert history[1]["tape"]["audio_sha256"] == sha(AUDIO_2)


def test_only_owner_can_change_transcription_authority(
    direct_vm, direct_deploy, direct_alice, direct_bob
):
    direct_vm.sender = direct_alice
    contract = direct_deploy(CONTRACT)
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("Only the contract owner may configure authority"):
        contract.configure_transcription_authority(addr(direct_bob), "Fake", KEY_FP)
