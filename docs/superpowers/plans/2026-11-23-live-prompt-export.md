# Real prompt export after full planner audit
Use superpowers:executing-plans and TDD.
Evidence:2399receipts verified by real planner;1373rejected_input,6aborted,1020running=970train/50validation. Original quotas remain denominators. No silent repair or replacement. Approved distill/export excludes failed planner rows and reports reasons.
Design: new main_prompt_runtime.py binds immutable in-memory replay of all responses to sourceworkload/runtime/receipts and exactgenerationarguments. Real make_planner_node parses replies; real make_retriever_node queries existing pinned Qdrant. Full points/config/embedding fingerprint before and after rendering; metadata probe during calls. Save raw export with full split and explicit deficits; it remains not training-ready.
- [x] RED tests for replay exact args, wrongembeddedID, changed response/request/identity, incomplete batch and duplicate requests.
- [x] Implement replay and runtime CLI; ensure workload binds validated source/statements/split before retrieval. Include provenance hashes and retrieval pin checks.
- [x] GREEN regression tests/Ruff; independent review; execute real export in isolated background container with no paid teacher calls.
Subsequent step: review actual rendering attrition and derive explicit no-resampling training split970/50(or fewer if retrieval fails), keep original all-ID denominators; tokenizer length preflight;GPU smoke;training. No finalbenchmark inference.
Ruling: retain original planner, its rejections and malformed outputs; use approved export skip policy rather than invent requirements. Internal validation loss will cover reachable subset, not all120 or generalization. Report both denominators.

Verification: replay/final-publication-check RED observed; training-dataset missing-module RED observed;57integrationtests and46subsequentfocused tests passed; relevant Ruff passed after formatting. Fresh reviews noCritical/Important. Actual export1020=970train/50val,zero retrieval deficits; all1379deficits fromplanner. Tokenpreflight1020,zero drops,max11510,maxprompt11365,recommended11776; GPU smoke running.
Final: minor (deferred): targeted changed-vector/same-count index regression and exact16384token-boundary regression absent; runtime fullindex check and actualtoken preflight verified.
