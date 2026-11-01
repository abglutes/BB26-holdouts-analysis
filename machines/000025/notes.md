# #25: see ../000024/notes.md (combined #24/#25 report).

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Width grows like t^0.5 (fitted exponent 0.499 over 2^19..2^36 steps); at 8.1e10 steps the extremes are -176,084 and +88,200 (left about twice the right) and the tape has about 23,000 periodic blocks. Right-record tapes end (121)^j 1 4 2 2 2 1 4 1 0 after an irregular word over {1,2,3,4}; left-record tapes end ... 0 4 (324)^k 3 0 5553 after an irregular prefix over {0..5}. Early right-record steps 1,8,27,58,105,166,243,330,457,564,709,848,1057,1228,1461,1700,2019,2182,2457,2670; no gap law fitted. Halt cell A5 is never read (usage A5 = 0 to 8.1e10 steps). Analysed with fastsim; no FAR/frontier tools run.

### Proven claims

### Computed claims
- fastsim vs naive engine: identical steps, tape, usage counts and record counts at 2e8 steps; no halt to 8.10e10 steps (90 s run); A5 never read.
- Width exponent 0.499 over checkpoints 2^19..2^36; left/right records 176,084 / 88,200 at 8.1e10 steps.
- Right-record tapes of records 9..20 all end (121)^j 1 4 2 2 2 1 4 1 0; left-record tapes end 0 4 (324)^k 3 0 5553 (records at steps 380..2318).

### Open claims
- Nothing proven; no gap law, no macro-rules, no FAR certificate (not run).
- The irregular middle word is unexplained; a counter or chaotic map cannot be excluded.

### Next steps
- Turning-point trace (as for #24) to find the configuration family at records and the rules of the (121)^j and (324)^k zones.
- Fit the right- and left-record gap sequences and test for a hidden counter driving the irregular word.
- Run the FAR ladder and original-repo tool `frontier` 25.

### Horizon log
- 2026-10-28 · 172000000000.0 steps · Run to 1.72e11 steps (2x), A5 unread. Halt symbol 5 is non-local (286M writes in 2e9 steps, up to 6,941 live at once, lifetimes to 3e6).
<!-- /BB:OBSERVATIONS -->
