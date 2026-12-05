# AI safety rules (enforced in code and tests)
- Provider failure returns HTTP 503 with a clear message. No fabricated output (tests: test_ai_assist_honest_failure, test_provider_never_fabricates_without_key).
- CV uses only user-provided facts and lists what is missing (test_cv_never_invents, cv summary prompt restricted to supplied facts).
- Applications need explicit confirmation (test_apply_needs_confirm).
- Employers see skills and match only, never accessibility preferences (test_employer_sees_no_prefs).
- Disability is never a ranking input. Matching uses skills only.
- Admin AI view shows counts by intent only, never message text.
- Sign-language translation is not implemented and never claimed.
- The agent has no apply tool; unknown tool names are rejected; tool steps are capped at 5 (tests: test_agent_cannot_apply, test_agent_loop_is_capped).
- add_skills and save_cv_fields only receive what the user stated (enforced by the system prompt; verify with a live model).
