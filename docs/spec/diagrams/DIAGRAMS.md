# Quantum Preflight diagrams

**Status: draft.** These diagrams describe the planned Core design in [SPECIFICATION.md](../SPECIFICATION.md). Nothing shown here is implemented yet.

## 1. Overall skill architecture

```mermaid
flowchart TB
  user([User]) --> host[AI assistant host<br/>Claude Code first]
  host --> skill[SK: SKILL.md and references]
  skill --> scan[SC: pqc_scan.py<br/>read-only, no network]
  skill --> probe[TL: check_tls.sh<br/>one named target]
  skill --> policy[RF: policy-registry.json]
  scan --> repo[(User repository<br/>scan root)]
  scan -. explicit input .-> ignore[--ignore-file]
  probe --> target[(Authorised TLS target)]
  probe -. explicit input .-> ca[--ca-file]
  scan --> out[Reports: legacy JSON, json-v2,<br/>Markdown, text]
  probe --> pout[Probe text or JSON]
  out --> report[RP: QUANTUM_SAFE.md<br/>and assessment report]
  pout --> report
  report --> user
```

Only the scanner and probe enforce boundaries in code. Edits, commands and publishing are governed by the action catalogue and host permissions (advisory).

## 2. Onboarding and mode selection

```mermaid
flowchart TD
  start([User arrives]) --> ask{What do you want to do?}
  ask -->|Learn| learn[Plain-language explanation<br/>and checklist<br/>no capability checks]
  ask -->|Assess| caps1[Check read and run capabilities]
  ask -->|Plan| caps1
  ask -->|Migrate| caps2[Check read, run and write]
  ask -->|Verify| caps1
  ask -->|Maintain| caps1
  caps1 --> four[Four sections:<br/>what I can do, what you want,<br/>what I found and how I know,<br/>what to do first]
  caps2 --> four
  learn --> four
  four --> decide{Decision needed?}
  decide -->|yes| approve[Ask for approval<br/>or refer to a person]
  decide -->|no| done([Continue or finish])
```

## 3. Capability detection

```mermaid
flowchart TD
  need[Mode needs a capability] --> inscope{Within the scope<br/>the user granted?}
  inscope -->|no| denied[State denied or not_tested<br/>offer safe alternative]
  inscope -->|yes| which{Which flag}
  which -->|read_repo| r[List root, read one named file]
  which -->|run_commands| c[Run bundled scanner --version<br/>never repository code]
  which -->|write_files| w[Approved scratch write,<br/>read back, remove]
  which -->|network| n[Never probed for detection<br/>permitted after authorisation]
  which -->|delegate| d[Separate session returns<br/>its own artefact]
  r --> rec[Record state, evidence, scope, time]
  c --> rec
  w --> rec
  n --> rec
  d --> rec
```

## 4. Assessment workflow

```mermaid
flowchart LR
  s1[Agree scope] --> s2[Check capabilities]
  s2 --> s3{Can run scanner?}
  s3 -->|yes| s4[Run scanner json-v2<br/>observed findings, coverage]
  s3 -->|no| s5[Read code: inferred findings<br/>or user-reported]
  s4 --> s6[Contextual review]
  s5 --> s6
  s6 --> s7[Prioritise: tier, owner,<br/>disposition, policy entry]
  s7 --> s8{Authorised TLS target?}
  s8 -->|yes, approved| s9[Run probe]
  s8 -->|no| s10[Report]
  s9 --> s10
  s10 --> s11[Optional: Plan mode]
```

## 5. Evidence flow

```mermaid
flowchart LR
  tool[Scanner or probe run] --> rec[Evidence record<br/>run_id, tool, provenance,<br/>level, proves, maker,<br/>independence, result]
  user[User statement] --> ur[Finding: user-reported]
  read[Assistant reading] --> inf[Finding: inferred]
  rec --> obs[Finding: observed]
  obs --> rep[json-v2 report]
  ur --> rep
  inf --> rep
  rep --> md[Markdown and<br/>QUANTUM_SAFE.md]
  rep -. never adds fields .-> legacy[Legacy JSON<br/>five keys]
```

## 6. Approval boundaries

```mermaid
flowchart TD
  act[Proposed action] --> cls{Classified?}
  cls -->|no| deny[Denied: ask the user]
  cls -->|Read| ok[Allowed within scope]
  cls -->|Scratch| sg[Session grant<br/>cleanup included]
  cls -->|Change set, Command,<br/>Probe, Publish| one[Single-use approval<br/>exact scope and revision]
  cls -->|Human-only| hp[Refuse; prepare instructions<br/>for the person]
  cls -->|Never| nv[Refuse]
  one --> lapse{Scope or revision changed?<br/>Session ended?}
  lapse -->|yes| re[Approval lapsed: ask again]
  lapse -->|no| run[Perform once]
```

## 7. Verification workflow

```mermaid
flowchart TD
  ch[Change prepared by maker] --> cls{Change class}
  cls -->|C1, C2| v1[Separate role verifies<br/>sequential allowed, labelled]
  cls -->|C3| v3[Separate role verifies<br/>rollback tested on disposable data<br/>qualified human review]
  cls -->|C4| v4[Prepared only<br/>plan and rollback tested on fixtures<br/>qualified human review]
  v4 --> person[Person executes and records outcome]
  v1 --> rec[Evidence record with independence]
  v3 --> rec
  person --> rec
  rec --> done{Required tests passed, evidence recorded<br/>and required review present?<br/>C4 also: person-recorded outcome}
  done -->|no| inc[Change incomplete]
  done -->|yes| comp[Change complete]
```

## 8. Milestone dependencies

```mermaid
flowchart LR
  spec[05b specification<br/>reviewed] --> m1[M1 Freeze upstream contract<br/>and shared schemas]
  m1 --> m2[M2 Scanner safety<br/>and reports]
  m1 --> m3[M3 Trustworthy<br/>TLS probe]
  m2 --> ig[Integration gate]
  m3 --> ig
  cit[H-08 primary citations] --> m4
  ig --> m4[M4 References, skill,<br/>sample apps]
  m4 --> rel[Phase 10 release gates<br/>including independent review]
```

Prepared with AI assistance.
