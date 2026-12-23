# Three sharp bounds for improving one ta40 schedule

We fix a feasible schedule of length 1673 on the standard 30-job, 15-machine Taillard ta40 instance. We ask how many machines must change **non-adjacent** relative orders to shorten this particular schedule. Three complementary exclusion proofs and one feasible witness give exact answers.

Both machine orders in [orders.json](orders.json) were computed in this project. The reference was obtained from scratch by tabu search with path relinking and intermittent insertion outside the critical block. Its first improvement here came from a restricted search that chose sets of machines using necessary conditions. This study is separate from the [public-reference exclusions](../width/README.md). **The witness makespan is 1672.** The [pinned benchmark table](https://github.com/ScheduleOpt/benchmarks/blob/68e5de6ecf1627425f3e3cbf896341aa053c4846/jobshop/README.md) reports an upper bound of 1669. We claim neither a makespan record nor global optimality.

## Result

For a schedule S, let s(t) be the largest reference position difference of any pair reversed on machine t, with zero for an unchanged machine. Let B(r) count machines with s(t) ≥ r. Minimize each quantity over all feasible schedules of makespan at most 1672.

| Threshold r | Proven minimum B(r) | Sets of size B(r)−1 covered | Machines in the witness with s(t) ≥ r |
|---|---:|---:|---|
| 2 | 5 | 1365 | 2, 3, 5, 7, 12 |
| 3 | 4 | 455 | 2, 5, 7, 12 |
| 4 | 1 | 1 | 12 |

The same witness attains all three minima and has maximum span four. For r ≥ 5 it attains zero. Its 35 inversions are a descriptive count. No minimum total inversion count is claimed. Machine numbering starts at zero. All three minima depend on the reference, even among equal-makespan schedules.

## How the bounds meet

For each threshold r choose a set E of machines free of reference restrictions. Outside E, require every pair separated by at least r positions to keep its order. Job chains and unit-capacity constraints hold throughout. The [independent verifier](../width/wcheck.py) propagates release and tail bounds, prunes prefix graphs on restricted machines and uses load and forced-order deductions on free machines. Failed literals and both branches of every unresolved split are replayed. See the [deduction rules](../width/README.md).

An infeasible relaxation for E excludes every subset of E. Each file covers all k-subsets, proving B(r) ≥ k+1. At r=2 just 32 masks cover every four-machine choice. At r=3 the verifier closes all 455 choices of three machines. At r=4 it closes the empty exception set. The checker then reconstructs both schedules and measures the reversed pairs directly. Positive integer processing times make the earliest schedule for any feasible order integral, so checking 1672 also covers real-valued start times that improve on 1673.

For discovery at r=2, we grew infeasible exception sets in shuffled machine order. Every complement gives a set of machines that any improvement must hit with a non-adjacent inversion. We tested the smallest machine sets hitting the sampled conditions. On mask 4268, continuing an initially depth-limited branch with the reference direction preferred found the witness. The proof files stand independently of the heuristic used to choose this branch.

## Reproduction

Use a standard Python 3.10+ installation and the pinned ta40js.txt from the [parent instructions](../README.md). The raw benchmark is not bundled. Run from the repository root.

```sh
python frontier/check.py --data inputs --inputs-only
python frontier/check.py --data inputs
```

The quick command checks input and proof digests, operation membership, job precedences, acyclicity, serialized schedule digests, both makespans and the inversion profile. It also runs feasible controls. The second command validates every lower bound. Allow tens of minutes or more on one CPU. Machine orders encode operation j,k as 15j+k with both indices zero-based.
