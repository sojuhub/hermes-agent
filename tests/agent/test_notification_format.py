from agent.notification_format import (
    format_result_first_message,
    format_result_first_system_message,
)


def test_format_result_first_message_with_meta_and_footer():
    text = format_result_first_message(
        "Done.\n",
        meta_lines=["job: sync", "job_id: abc123"],
        footer="Manage it later.",
    )

    assert text == (
        "Done.\n\n"
        "job: sync\n"
        "job_id: abc123\n\n"
        "Manage it later."
    )


def test_format_result_first_message_omits_empty_sections():
    assert format_result_first_message("Only body", meta_lines=["", None], footer="") == "Only body"


def test_format_result_first_system_message_wraps_result_first_content():
    text = format_result_first_system_message(
        "Watch matched.",
        meta_lines=["pattern: ERROR"],
        footer="suppressed_matches: 2",
    )

    assert text == (
        "[SYSTEM: Watch matched.\n\n"
        "pattern: ERROR\n\n"
        "suppressed_matches: 2]"
    )
