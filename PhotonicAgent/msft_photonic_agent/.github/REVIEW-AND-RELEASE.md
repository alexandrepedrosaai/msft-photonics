# Review and release protocol

## Scope decisions

Classify each change as model, numerical algorithm, input/output contract, packaging, or runtime integration. A change may span groups, but identify the primary risk. Moving a routine across files is usually a packaging change; changing unit conversion is a scientific contract change even if it touches one line. Record whether the effect is on the first-bit timing, final-bit completion, received power, inference error, logical quantum state or an independent analytical example. A release note should not conflate the categories.

For model changes, name the original reference assumptions and point to a fixture that isolates the new behavior. Confirm that calibrated or measured values are not silently replaced by illustrative coefficients. If adding measurements, retain only data authorized for sharing and record its scope, acquisition circumstances, units and uncertainty. A citation to a published description does not by itself populate calibrated parameters. Do not describe a route synthetic model as an installed path. For implementations of a known formula, write the equation and show how code variables map to terms.

## Review roles and independence

Have a domain reviewer check model validity and a software reviewer check failure behavior, interface stability and portability when either changes significantly. A reviewer should rerun a small representative case without cloning the author's local environment or copying their output. For parity work, preferably use a mathematical invariant or an independently calculated reference in addition to comparing languages. A replayed test is useful for regression but does not establish that all interfaces and numerical regimes are covered.

When the result is approximate, explain how the tolerance was chosen. Check support for both near-zero and nonzero values. A broad absolute tolerance can hide a meaningful leak in a lossless model; a relative tolerance alone can fail nonsensically where the exact result is zero. Never remove a failing case solely because it is inconvenient. If its assumptions are invalid, replace it with a valid test and record why the old check was misleading.

## Interface and compatibility checks

Verify the established report generator command from the package root and verify an output path with spaces if changing launch wrappers. The report uses structured JSON and SI fields; presentational conversions should not remove numeric precision in the underlying result. Add new fields rather than reusing names for different units. Document errors and specify which outputs are intentionally absent. For adverse inputs, distinguish invalid values, numerical limits, missing tools and unavailable runtimes. A version bump does not by itself justify breaking scripts that are still useful.

Code review should look for dependencies that run at import time, writes outside designated locations and shell arguments that are split inadvertently. The examples should work with an ordinary user account. Do not insert credentials, enable remoting, or change system settings to make a smoke test pass. A local workflow configuration may reference standard hosted runners, but examples and delivery must remain usable without hosted workflows using the documented CLI. Avoid uploading generated data by default; retain only evidence explicitly scoped to the job.

## Artifact acceptance

Unpack the exact candidate ZIP into an empty ordinary directory and compare its root and expected files. Verify ZIP integrity and size per immediate directory, counting the original member sizes before compression. Empty folders and folders containing only descendants do not meet the contract. Record the total compressed size separately; a ZIP composed primarily of source and text compresses well. Do not add generated copies, random bytes, unused executables or filler prose to meet a quota. Useful analytical fixtures are tied to tests and describe how they were derived.

Check that the package still contains the application, validation fixtures, runnable verification script, and known limitations. Keep the old and new archives distinct; do not silently replace the previous file. The inventory should exclude local caches, virtual environments, debug symbols and private scenario outputs. To compare two releases, list changed filenames and the uncompressed direct-directory totals and then compare scientific outputs under identical inputs. File layout and science should be separate sections of a release note.

## Evidence levels

Use explicit verbs: implemented, compiled, executed, compared, or proposed. A code sample being present is weaker evidence than it being compiled. A successful local execution does not imply a hosted service was configured. Matching analytical tests does not imply real-device verification. For optional components such as Q# or PowerShell, record what was unavailable; do not infer a pass from another language's result. Report the version of any compiler used, the platform and the verification command.

When tests fail, capture minimal evidence and identify which claims can still be made. A missing Windows interpreter does not invalidate a locally executed native parity check, but it does prevent claiming Windows verification. For mathematical disagreements, preserve both outputs and resolve the mismatch before labeling the model validated. If the problem is strictly a packaging contract violation, fix and rebuild the artifact before reporting sizes.

## Distribution checklist

A release note should answer: what changed, which interfaces are preserved, which mathematical checks ran, how to reproduce them, where optional modules fit, and what the archive guarantees. Include a digest when handing the file to another machine or storage system, and protect that digest when authenticity matters. Do not publish CI secrets or absolute temporary paths that identify other users. Keep unfinished changes out of the documented baseline. Circulate only a versioned archive after clear naming and validation; archive publishing and network submission are separate actions from building a ZIP.

If an issue is discovered after delivery, retain the original checksum and issue a replacement with a new filename and a concise correction. Mention whether a numerical result, evidence claim or file packaging was wrong. Where possible make the correction reproducible from a new test or focused fixture rather than relying on an unexplained one-off edit. Preserve a small before-and-after example so future reviewers can see why the change matters.

The size policy is not a code-line target: report code, tests, analytical fixtures and documentation separately when interpreting an increase. Reference vectors must be consumed by a named validation harness.
