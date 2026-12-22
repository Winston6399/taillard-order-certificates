# How many machines must change to beat the bound?

The [original certificates](../README.md) establish how far apart at least one reversed pair must be in each reference order. Here we prove a lower bound on the **number of distinct machines** that must contain such pairs. The three cases use exactly the same pinned inputs and references as the original study.

For machine t, let s(t) be the largest difference of reference positions among pairs that appear in reverse order in a proposed schedule. Use zero if there are no inversions. Define B(r) as the number of machines with s(t) at least r. The columns below are necessary conditions on **any** schedule with makespan at most H.

| Instance | Machines | Reference | Pinned UB | H | B(2) at least | B(3) at least | Total inversions at least |
|---|---:|---:|---:|---:|---:|---:|---:|
| ta30 | 20 | 1584 | 1584 | 1583 | 5 | 2 | 12 |
| ta40 | 15 | 1670 | 1669 | 1668 | 11 | 4 | 27 |
| ta44 | 20 | 1978 | 1978 | 1977 | 8 | 3 | 20 |

For example, on ta40 even **ten freely reordered machines**, chosen in any way, are insufficient if the other five use only disjoint adjacent swaps. The reference has length 1670, so a solution of length 1669 is outside this statement. Existence of a schedule meeting H remains open here. The results concern these specific reference orders and do not establish global optimality, an improved makespan or priority.

The inversion bound follows by counting. If a reversed pair has span s, then each of the s−1 intervening operations reverses order with at least one endpoint. This gives at least s inversions on the machine. Summing s(t) gives the sum of B(r) over positive r. Use B(1) ≥ B(2) and the table, plus B(4) ≥ 1 from the original certificates for ta40 and ta44. The separate minima need not be attainable simultaneously.

## Certificate

A proof for threshold r and exception set E retains every original comparison at distance at least r on machines outside E. Machines in E have no reference restrictions. The job precedences, positive processing times, unit machine capacities and nonpreemption still apply everywhere. If H is impossible for E it is impossible for any subset of E. For each file with parameter k, the checker explicitly covers every k-subset by at least one certified E. This proves B(r) ≥ k+1. Integer targets lose no feasible order because the earliest schedule for a feasible orientation has integer start times.

| File | Subsets covered | Exception masks replayed |
|---|---:|---:|
| ta30_2_4 | 4845 | 3410 |
| ta30_3_1 | 20 | 20 |
| ta40_2_10 | 3003 | 1191 |
| ta40_3_3 | 455 | 230 |
| ta44_2_7 | 77520 | 4374 |
| ta44_3_2 | 190 | 190 |

Each mask is a bit set on zero-based machine numbers. A literal [t,u,v] means that reference position u on machine t precedes position v. To generate witnesses we greedily enlarged immediately excluded sets, then used failed orientations and binary branching on unresolved masks. The verifier checks the following deductions independently.

* R and Q bound the time before and after an operation. Propagate job chains both ways. On restricted machines use the prefix graph from the original study. Each transition adds a position less than r above the smallest missing position. Minimum forward and backward lengths give lower bounds at its ends. Delete transitions that cannot fit H and take the minimum supported heads and tails for each operation.
* On free machines, discard any orientation u before v with R(u)+p(u)+p(v)+Q(v) > H. For any set S with R ≥ a and Q ≥ b, its load L must satisfy a+L+b ≤ H. For x outside S, if min(a,R(x))+L+p(x)+b > H, x must follow **all** of S. Otherwise the last operation of their union belongs to S, contradicting the time bound. Use the symmetric argument with min(b,Q(x)) to force x ahead of S. Take transitive closure and reject cycles. Lower-bound the completion of forced predecessors by processing them in release order without idle time when work is available. Apply the reversed argument to successors. These are relaxations.
* A failed literal is accepted only after propagation excludes its orientation. Enforce the opposite orientation. Each unresolved split must close in both directions. Propagation alone may close a node before the end of its witness. No time limit or search status is an exclusion rule.

## Replay

Use Python 3.10+ and the standard library. From the repository root, obtain the pinned inputs via the [parent instructions](../README.md). The five required files are bks.json, solutions.json and the three taXXjs.txt files. No benchmark files are included.

```sh
python width/test_width.py
python width/replay.py --data inputs --inputs-only
python width/replay.py --data inputs --instance ta40 --radius 2
python width/replay.py --data inputs
```

The input-only run checks file digests, reconstructs the reference schedules and runs positive controls. A full run can take several hours. The verifier uses a bounded cache keyed by all local inputs. Pass `--plain` for uncached checks. The included counts are from single-process replays of individual proofs using both implementations across the suite. Timing varies by machine. The generator and its search history are unnecessary for verification.

The tests include 600 small release and tail instances with enumeration of all permutations, feasible reference controls, an impossible horizon and rejection of false or incomplete witnesses. The claim is a reproducible computational exclusion for six parameter settings. It has not been peer reviewed.
