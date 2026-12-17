# PATCHES: lab paths in the shipped copies

## In plain words
A few lab files name lab folders: the drivers call the lab's memory-cap launcher and name the lab folder of this lane,
and the logs and verdict printouts record the commands they ran; one bar names the temporary working folders of two seats. Each shipped copy has those folder names replaced by
placeholders from one fixed table, `tools/path_patch.json`, applied in the order below. The substitution is exactly
reversible: `tools/check_pins.py` restores each patched file in memory and checks that the restored bytes have the lab
sha256 (`tools/pins.json`; for sealed and pinned files that is the ledger pin). Nothing was redacted in this release.

No placeholder is functional. A run with a patched driver needs the paths restored or replaced (REPRODUCE.md).

## Substitution table (applied in this order; restored in reverse order)

| Entry | Placeholder | What the original names |
|---|---|---|
| R1 | `<MEMCAP>` | the lab's memory-cap launcher, a wrapper that runs Python under a memory limit (38 characters) |
| R2 | `<LAB>` | lab folder of this lane, the parent of symm/ and zero/; reproduce/ mirrors it (14 characters) |
| R3 | `<LAB-POSIX>` | the same lab folder, as written by the POSIX shell (14 characters) |
| R4 | `<SCRATCH>` | the word naming the seats' temporary working folders, which are not shipped (10 characters) |

## Patched files

| File | Pinned | Original sha256 | Patched sha256 | Entries (count) |
|---|---|---|---|---|
| reproduce/symm/cc/run_symm.sh | yes | `5d88e7c39be3c2ac38bac421e11d3e3bcac12b93079c9925bcdaf8717a2b1d73` | `274a2fc20054cf8dc2e084ed1849afa33e51fa80876895e88f3a7bdd9ced13b8` | R1: 1 |
| reproduce/symm/cc/runs/main/final.log | yes | `cb7aa6c54a362ba3e0816ec85956710f66d42fe7605a9d7d05ee99b4093f69f4` | `2325363e6be16273fb7ed31c6b99bc9a08fdc1f0d1ec533ccf616d9a59d8b946` | R1: 4, R3: 4 |
| reproduce/symm/cc/symm_controls.py | yes | `3c8f600719a52ed54a9447fa3a575135e7cfcbb5c97af15ae7889148a1bbac73` | `20f56330f5f64ff1249acea380c5f27a6ff2932fc1a9202f99102122fc50bbd0` | R1: 1 |
| reproduce/zero/cc/BAR-ZERO-T1.md | yes | `a31966a682d9267ad3a88f21a41ce373b1077995c9e024962bbe24fa94254a1c` | `8f260a661c10addcac6c6bfb9173d520d465dab90d6753742c8c5252d2eb4e4a` | R1: 1, R4: 2 |
| reproduce/zero/cc/n4_plant_t1.py | yes | `3a3b37f2b50b2e8db273ec5d4c3d8681869c3f23cf0e29286e19c754e667b002` | `9731c1b425200229f50e695dfe69c63d937f529cb3b186b1ac311a8a61fae5cb` | R2: 1 |
| reproduce/zero/cc/run_zero_t1.sh | yes | `d0ed2aa100bc83ade3a3744a26ed7de1f91430103e7a17af04f35a2123101f3e` | `08a4643e9f854074a4e5e861a142d74c50ee606144a4edc37b3daf6468155dd8` | R1: 1, R2: 3 |
| reproduce/zero/cc/runs/t1/run.log | yes | `9cd42da494ed93a2e138c90762b18c1d3d409ece8abf37a9b654dd6a64f316bc` | `e66a12cd7d5802f590db772d638636de45fbab8d26f6dd28a60d49e7e05904d4` | R1: 9, R2: 18 |
| reproduce/zero/cc/runs/t1/verdict.out | yes | `ca4a7f1b1bc64ea11b04354bf15fb3a05c2ecc8b67640b3febe31c4392c7cdef` | `665e48713186eda3a1169bf736eb984699d15d785b82173dac90de085047c066` | R2: 1 |
| reproduce/zero/t2/run_zero_t2.sh | yes | `6714850817fe577121a0d012c12655b4150e41b3ae988a3039a219956eb7d7e4` | `d3d6af35e3c02258e39d7cb97410e3e40b0ad9b219002c8d6ae3da9c46fe324d` | R1: 1, R2: 3 |
| reproduce/zero/t2/runs/t2/run.log | yes | `8cb8be56889b217219dbd5b868820d389a5d7adc23a84bf887302a1eb0ed0df3` | `39e906f8ac6148eab46b0a9bef67c3c0b37d0971162f2c03d3878036307660c6` | R1: 13, R2: 26 |
| reproduce/zero/t2/runs/t2/verdict.out | yes | `d3cfa40bf65b13d5dc19e9c7d1c7af1b15e1588c0fb86f9b7a65f4f4713b236d` | `f05db73b85dd5b09206433b12ea28c87bd1ea1967356dd0e10bf38aeaca55df2` | R2: 1 |
