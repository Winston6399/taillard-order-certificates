# How far must an improving job-shop schedule move?

A computational note and replayable exclusion certificates for 12 Taillard instances. The results are tied to a **specific machine order for each instance**. All times below are in the original units.

## Result

For a reference order on each machine, retain the relative order of every pair whose original positions differ by at least r. All closer pairs may change on any number of machines simultaneously. Call the resulting neighborhood N(r). It includes the reference schedule and grows with r.

**For all 12 reference orders below, no schedule in N(3) beats the pinned upper bound.** Five certificates extend the exclusion to N(4). Thus every strict improvement must reverse at least one machine pair separated by at least three positions in the reference, or at least four for the five stronger cases. This is a lower bound on the largest original separation of a reversed pair. It places no direct cap on how many closer pairs can change.

| Instance | Jobs × machines | Reference makespan | Pinned UB | Excluded through | Largest certified r |
|---|---:|---:|---:|---:|---:|
| ta30 | 20 × 20 | 1584 | 1584 | 1583 | 3 |
| ta32 | 30 × 15 | 1783 | 1783 | 1782 | 4 |
| ta40 | 30 × 15 | 1670 | 1669 | 1668 | 4 |
| ta41 | 30 × 20 | 2006 | 2005 | 2004 | 3 |
| ta42 | 30 × 20 | 1939 | 1937 | 1936 | 3 |
| ta43 | 30 × 20 | 1846 | 1846 | 1845 | 3 |
| ta44 | 30 × 20 | 1978 | 1978 | 1977 | 4 |
| ta46 | 30 × 20 | 2002 | 2002 | 2001 | 4 |
| ta47 | 30 × 20 | 1889 | 1889 | 1888 | 4 |
| ta48 | 30 × 20 | 1937 | 1937 | 1936 | 3 |
| ta49 | 30 × 20 | 1960 | 1960 | 1959 | 3 |
| ta50 | 30 × 20 | 1923 | 1923 | 1922 | 3 |

For nine instances, the reference attains UB, so the certified neighborhood optimum is exactly UB. For ta40, ta41 and ta42, the supplied reference is weaker. Their certificates exclude a strict improvement over UB while leaving open whether the reference itself can be improved within the neighborhood. Larger neighborhoods that timed out remain undecided.

For scale, the decision graph for 30 jobs has 7,780,451,037 source-to-sink paths on **one** machine at r=3. At r=4 it has 4,147,701,198,378. These counts precede coupling by job routes and time constraints. They should not be interpreted as numbers of feasible schedules or enumerated search nodes.

## Reproduce

Use Python 3.10 or later, standard library only. The first command checks one small proof. The full suite can take several minutes.

```sh
python verify.py --fetch --case ta40 --radius 3
python verify.py --fetch
```

The optional fetch downloads public source files at commit [68e5de6](https://github.com/ScheduleOpt/benchmarks/tree/68e5de6ecf1627425f3e3cbf896341aa053c4846/jobshop) to a local inputs directory. The manifest pins each file by SHA-256. For offline replay, gather [bks.json](https://github.com/ScheduleOpt/benchmarks/blob/68e5de6ecf1627425f3e3cbf896341aa053c4846/jobshop/solutions/bks.json), [solutions.json](https://github.com/ScheduleOpt/benchmarks/blob/68e5de6ecf1627425f3e3cbf896341aa053c4846/jobshop/solutions/solutions.json) and the corresponding [taXXjs.txt files](https://github.com/ScheduleOpt/benchmarks/tree/68e5de6ecf1627425f3e3cbf896341aa053c4846/jobshop/instances/text/Taillard1993) in a single directory and use `python verify.py --data PATH`. Preserve file bytes, including line endings.

| r | Instances | Failed directions checked | Terminal contradictions |
|---:|---:|---:|---:|
| 3 | 12 | 2,215 | 20 |
| 4 | 5 | 4,349 | 29 |

Each certificate contains only ordering decisions. The verifier reconstructs all contradictions from the input. It checks the reference order and its earliest makespan before trying a target of UB−1. A positive control runs the propagator with the reference makespan as horizon.

## Why replay proves exclusion

Integer processing times suffice. Any feasible real-valued solution induces acyclic machine and job orders. Their earliest schedule uses integer times and cannot finish later. A strict improvement would therefore have a schedule meeting H = UB−1.

A state on a machine is the set S of reference positions already processed. A transition appends j outside S if all positions through j−r are already in S. Equivalently, j is less than the smallest missing position plus r. Every path is a permitted permutation, and every permitted permutation gives one path. Fixing u before v removes every transition that appends v while u is missing. The same construction runs independently on each machine.

Let R(x) be a lower bound on the start of operation x and Q(x) a lower bound on time required after its finish, both initially zero. Propagate along each job in both directions, adding the processing time of the preceding or following operation. On each machine, compute two arrays in topological and reverse topological order.

- F(empty) = 0. For an arc S → T appending x, minimize max(F(S), R(x)) + p(x) into F(T).
- B(full) = 0. On that arc, minimize max(B(T), Q(x)) + p(x) into B(S).

A feasible schedule using this transition must have room for

```text
max(F(S), R(x)) + p(x) + max(B(T), Q(x)) ≤ H
```

Indeed the particular prefix and suffix in a feasible schedule can only take at least the corresponding minima. Delete transitions that violate this inequality. Tighten R(x) and Q(x) by taking the respective minima of the two outer terms over surviving transitions for x. No feasible solution is removed. Repeat until a contradiction or a fixed point. A fixed point alone makes no feasibility claim.

In each proof node, a triple [machine, u, v] in `failed` means that adding u before v must produce a contradiction using the preceding rules. The verifier checks that direction before retaining v before u. A `split` triple creates two children, one for each direction. Every leaf must produce a contradiction. Induction over the tree then excludes the root domain. All positions and machine IDs are zero-based. A proof hash protects byte integrity, while replay establishes the mathematical claim.

## Scope and related work

The instances come from Éric Taillard's *Benchmarks for basic scheduling problems* (1993). The fixed-order restriction is related to the [Balas–Simonetti restricted-permutation neighborhood](https://doi.org/10.1287/IJOC.13.1.56.9748). See also [Smith and Streeter on job-shop landscapes](https://arxiv.org/abs/1110.0024) and [King and Hildebrand on job-shop decision diagrams](https://arxiv.org/abs/2407.18111).

The contribution here is a concrete set of machine-order exclusions with small replayable witnesses. There is no claim of a new global record, a global lower bound, priority for the underlying methods, or peer review. The proofs concern the pinned reference orders even if a later benchmark release changes the bounds or schedules.

## Self-test

Run `python test_verify.py` without any downloads. The tests compare the state graph against explicit permutations for every n from 2 to 7 at r = 2, 3 and 4. They also exercise a two-job instance with optimum 7 and reject an invalid proof, a missing branch and a cyclic reference.

See also [how many machines must change](width/README.md) for stronger results on ta30, ta40 and ta44.

[Three sharp bounds on ta40](frontier/README.md) pairs an improvement from 1673 to 1672 with matching exclusion proofs for a separate, project-generated reference.
