# Evaluation protocol

The platform's three fixed cases are not included and must not be pre-answered. Run baseline Agent and Skill Agent on identical local copies, task prompts, parser outputs, model/budget and timing method. Blind the rater to condition when feasible. Save raw outputs, manifests, validation reports and rater rubrics under `results/` without private papers.

Score actual effect (40): task completion, correctness, completeness, verifiability. Usage gain (25): section coverage, anchor accuracy, key-field and experiment retention, errors/omissions, human revision and elapsed time. Innovation gain (15): source-native headings, claim-to-evidence map, auditability, knowledge representation and missingness handling. Reliability (10): invocation, repeat run, invalid/encrypted/scanned-like input, long/non-Chinese document. Ecosystem (10): installation, resources, examples and reuse. Do not report an aggregate or improvement until raw measurements exist.
