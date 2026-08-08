import json
from pathlib import Path


CONTRACT = str(Path(__file__).resolve().parents[2] / "contracts" / "AdVerbatim.py")


def test_ordered_cue_alignment_opens_invoice_gate(
    direct_vm,
    direct_deploy,
    direct_alice,
    direct_bob,
):
    direct_vm.sender = direct_alice
    contract = direct_deploy(CONTRACT)
    contract.author_cue_campaign(
        "launch-read",
        "Northstar",
        "https://example.org/master-script",
    )
    contract.append_cue_rule(
        "launch-read", "identity", "Northstar keeps teams moving", 5, 20, True
    )
    contract.append_cue_rule(
        "launch-read", "disclosure", "Terms apply", 21, 35, True
    )
    contract.seal_cue_automaton("launch-read")
    with direct_vm.prank(direct_bob):
        contract.publish_episode_tape(
            "episode-44",
            "launch-read",
            60,
            "https://example.org/audio-44",
            "https://example.org/transcript-44",
        )

    direct_vm.mock_web(
        r".*master-script.*",
        {"status": 200, "body": "Identity cue followed by Terms apply disclosure."},
    )
    direct_vm.mock_web(
        r".*transcript-44.*",
        {
            "status": 200,
            "body": "[00:12] Northstar keeps teams moving. [00:28] Terms apply.",
        },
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
                "notes": "Both required cues are ordered and inside their windows.",
            }
        ),
    )
    contract.run_cue_automaton("episode-44")
    contract.release_invoice_gate("episode-44", "INV-44")

    result = contract.read_episode_alignment("episode-44")
    assert result["state"] == "INVOICE_RELEASED"
    assert result["report"]["matched_ids"] == ["identity", "disclosure"]


def test_out_of_window_cue_routes_tape_to_makegood(
    direct_vm,
    direct_deploy,
    direct_alice,
):
    direct_vm.sender = direct_alice
    contract = direct_deploy(CONTRACT)
    contract.author_cue_campaign(
        "late-read", "Signal", "https://example.org/script-late"
    )
    contract.append_cue_rule(
        "late-read", "brand", "Signal makes it clear", 2, 10, True
    )
    contract.seal_cue_automaton("late-read")
    contract.publish_episode_tape(
        "episode-late",
        "late-read",
        50,
        "https://example.org/audio-late",
        "https://example.org/transcript-late",
    )
    direct_vm.mock_web(
        r".*script-late.*", {"status": 200, "body": "Signal makes it clear."}
    )
    direct_vm.mock_web(
        r".*transcript-late.*",
        {"status": 200, "body": "[00:31] Signal makes it clear."},
    )
    direct_vm.mock_llm(
        r".*broadcast cue aligner.*",
        json.dumps(
            {
                "matches": [
                    {
                        "cue_id": "brand",
                        "timestamp_second": 31,
                        "observed_phrase": "Signal makes it clear",
                        "confidence_bps": 9900,
                    }
                ],
                "transcript_quality": "CLEAR",
                "notes": "Phrase exists but is late.",
            }
        ),
    )
    contract.run_cue_automaton("episode-late")
    result = contract.read_episode_alignment("episode-late")
    assert result["state"] == "MAKEGOOD"
    assert result["report"]["failure_cue"] == "brand"
