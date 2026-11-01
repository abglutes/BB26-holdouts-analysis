### Frozen-end counters: #10, #11, #12 and 77045 (combined analysis)

The full write-up and tools were in the original repository and are not part of this repo; the facts are summarised here and in the machine claims.
All statements are empirical (exact fits to simulation and re-runs on the machine); **none is a proof**.

**Common structure.** One tape end is frozen (left for #10-#12, right for 77045) and the other grows by one cell per record.
Each time the head returns to the frozen end, the tape word is the state of a hidden counter. The successor word is fixed by the
*carry zone* (prefix up to the deepest changed cell p) with no look-ahead (prefix code, 0 violations over 1e5-7e5 events per machine).
Carry zones come in *pumping families*: insert a repeated unit x into the old prefix and y into the new one, and the cost grows by a
fixed amount per pump. Growth events (the word gets 2 cells longer) cost exponentially many steps, following a first-order linear recurrence.

| Machine | Counter | Roots | Pump unit (cost per pump) | Growth gaps G(k) | Replay vs simulation (learned from 3e5 steps, replayed to 3e7) | Direct re-run on the machine |
|---|---|---|---|---|---|---|
| #12 | binary (+ ternary top) | 3 | `13 -> 14` (+4) | G(k+1) = 2G(k) - 4k - 4 | 786,432 / 786,432 events exact | 351 rule instances, 11 growth events, 0 failures |
| #11 | ternary (offset digit encoding) | 5 | `11 -> 10` (+8) | G(k+1) = 3G(k) - 16k - 36 | 797,162 / 797,162 exact | 689 instances, 11 growth events, 0 failures |
| 77045 | ternary, wall at the growing end | 11 | `55 -> 53`, `55 -> 35`, `5 -> 5` (+4) | alternating, learned as shapes | 4,094,337 / 4,094,337 exact | 1,378 instances, 0 failures |
| #10 | base 4 | 28 | `3 -> 3` (+2), `33 -> 33` (+4), `22 -> 33` (quadratic) | G(k+1) = G(k) + 8k + 30 | 34,815 / 3,000,063 (stops at a two-parameter carry zone) | 3,289 instances, 11 growth events, 0 failures |

Block starts S_k and record laws (exact fits, from the original repository's counter tool): #12 S_k = 29*2^k - 20k - 23, record law T(n) = 29*2^(n/2) - 11n - 28 (even n);
#11 S_k = 9*3^k - 8k - 12; #10 S_k = 10*4^k - 4k^2 - 6k - 3, U_k = 10*4^k - 8k^2 - 6k - 10; 77045 two parity classes 18*3^k - 12k - 9 and 30*3^k - 12k - 19.

**What a proof still needs:** (i) the pump lemma for every pump count (induction on one unit crossing, a finite local computation),
(ii) closure and completeness of the grammar on the regular language of event words, (iii) the halt cell never read inside any rule.
**Open:** #10 needs a two-parameter pumping learner (runs of 2s and 3s) before its out-of-sample replay can succeed.