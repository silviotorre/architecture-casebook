# AC-003 | Runtime evidence

[Case study](../../AC-003.md) · [Runbook](README.md) · [Measurements](observed.json) · [Exporter retries](retries.log)
**Decision.** Keep separate signal exporters on a shared collector for the next trial. This brief stall gave no operational reason to fund dedicated collectors at this load. It did not exercise a reserved scheduler, compare a shared FIFO or establish a saturation limit.

Run 33657b664ebe0235 used the five Linux amd64 image versions in compose.yaml. Their extracted OCI filesystems ran under separate chroots in shared rootless Linux user, PID, mount and network namespaces. Loopback and static host aliases replaced Docker DNS. GOMAXPROCS was 2 per service. Loki received SIGSTOP and SIGCONT. Compose configuration passed validation with v2.36.2. Docker Engine execution remains unverified.

| Phase | Current gauge | Distinct visible logs at end | Sum of process RSS at end (MiB) | CPU seconds in phase |
|---|---:|---:|---:|---:|
| Baseline, 6 s | 6/6 | 120 | 728.42 | 0.25 |
| Loki paused, 12 s | 12/12 | Unobserved | 754.30 | 0.34 |
| Recovery, 12 s | 12/12 | 600 | 784.72 | 0.75 |

Alloy recorded 22 retry messages. The first post-resume probe completed at 0.741 s with all 380 expected IDs visible, including 240 generated during the stall. This is an upper bound on observed catch-up at probe resolution. The final query returned 600 distinct IDs with zero visible duplicates or unexpected IDs. All 30 trace lookups succeeded after recovery. Backend deduplication can hide repeated writes. Trace continuity during the pause was not measured.

The samples in observed.json contain [RSS MiB, cumulative user plus system CPU seconds] from Linux procfs before and after each phase. Initial summed RSS was 731.36 MiB. Shared pages can be counted twice. These are endpoint samples, not peaks. CPU excludes the driver and final trace checks. No energy or monetary cost was measured.

An initial calibration sent an incorrect OTLP logs field and yielded zero logs. The recorded trial used logRecords on the warmed stack. Only synthetic events were generated. This single run supports no production SLO. Repeat with matched no-fault controls and progressively higher rates before attributing memory growth to retries or selecting queue sizes.
