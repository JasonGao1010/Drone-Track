# Research Review

> Task: `/research-review` final readiness review for the current report, evidence chain, and supervisor-facing presentation risk  
> Mode: local execution using the project-local ARIS `research-review` skill. No delegated reviewer was used because this turn did not explicitly authorize subagents.  
> Timestamp: 2026-04-20 22:09 CST  
> Full timestamped artifact: `review-stage/RESEARCH_REVIEW_20260420_220952.md`

## Executive Verdict

The project is ready for supervisor-facing submission and is now in a true wrap-up phase rather than an algorithm-search phase.

The current workspace already has the key properties that matter for this task:

1. a complete research loop from baseline to diagnosis to targeted improvement;
2. a strong but honest metric ladder from B1 to tiled YOLO to clean R033/R034 to deployment/demo refinements;
3. explicit claim boundaries separating clean mainline, detector-level deployment route, and postprocessed demo route;
4. a completed review state with final verdict `READY`.

For the intended undergraduate research-potential evaluation, I would still rate the project around `9.0-9.1 / 10`. The strongest remaining risk is no longer technical performance. It is presentation drift: if the oral report or exported PDF blurs the distinction between clean algorithmic evidence and exact-video postprocessed demo numbers, the work will look less careful than it actually is.

## Current Strengths

### 1. The main research story is coherent and closed

The report now supports a stable narrative:

- classical RGB motion baseline saturates early;
- IR late validation and MOG2 are honest negative ablations;
- tiled YOLO is the first clearly stronger detector route;
- resolution-adaptive RGB branching fixes the low-resolution tiny-target failure mode;
- R033 and R034 are genuine clean-route algorithmic improvements driven by failure diagnosis, not threshold fiddling;
- R020, R023b, and R030 are deployment/demo layers with clearly narrower scope.

### 2. The claim hierarchy is now strong enough

The current report already contains the right distinctions:

- `R034` is the strongest clean center/presence and hard-case recall route;
- `R033` remains the slightly better clean strict-IoU@0.5 route;
- `R020-R017` is the strongest detector-level exact-video route;
- `R023b + R030` is the strongest final demo route under single-target postprocess assumptions.

### 3. IR is not a weakness if framed correctly

Not using IR as the final mainline is acceptable here because the project did not ignore IR. It tested IR late validation directly and found that it hurts the main objective on this dataset.

Safe framing:

> The paired IR stream was evaluated as an auxiliary validation cue, but in the current videos its contrast/alignment properties made late validation suppress true positives. Therefore the final system is RGB-first, with IR retained as a negative ablation rather than forced into the mainline.

## Remaining Risks

### 1. Oral presentation can still over-anchor on the final demo numbers

Recommended presentation order:

1. B1 `0.410`: task is genuinely hard.
2. YOLO v1 `0.812`: learned detector clearly beats classical motion.
3. R009/R010 to R033/R034: clean research value and failure-driven improvement.
4. R020: detector-level exact-video deployment route.
5. R023b/R030: final demo layer, explicitly postprocessed.

### 2. Clean-route continuity is still not the strongest axis

This is already handled honestly in the report, but it remains the main technical caveat:

- under the patched continuity metric, both R033 and R034 reduce corrected fragments relative to R010;
- R034 still does not improve fragment count over R033;
- R034 increases ID switches relative to both R010 and R033.

Therefore the strongest clean claim must stay:

> best clean center/presence and hard-case recall

and not drift into:

> best overall clean tracking quality

### 3. External validity remains intentionally narrow

This is acceptable for the task, but the report and presentation should keep the scope anchored to:

- the three local video groups;
- dataset-specific RGB-first evidence;
- exact-video deployment refinement for the strongest demo route.

## Final Recommendations

1. Treat the project as finished from a research-loop perspective unless new detector evidence or new data are added.
2. Do not reopen IR fusion just to "use the IR data more." The current negative ablation is already the more convincing scientific result.
3. Preserve the existing claim-boundary block, route matrix, and provenance wording in any exported PDF.
4. In oral presentation, lead with `R034` for research value and use `R023b + R030` only as the final demo layer.
5. If one sentence is added anywhere, add it near the strongest final metric:
   "This result is best interpreted as exact-video postprocessed final-system quality, not detector-native generalization."

## Conclusion

This workspace is ready to close out. The strongest next move is not another experiment; it is disciplined presentation. If the current honesty around IR, clean-vs-demo boundaries, and postprocess provenance is preserved, the project should present as a notably strong undergraduate research submission.
