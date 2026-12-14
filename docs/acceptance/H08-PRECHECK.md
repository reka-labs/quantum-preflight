# H-08 implementer pre-check: policy registry

Prepared with AI assistance on 14 December 2026, against `skills/quantum-preflight/references/policy-registry.json` (registry version 2026.12, `reviewed` 2026-12-11).

**Correction made after this pre-check (14 December 2026):** the `nsa-cnsa-2-faq` entry now cites FAQ version 2.1 as served by nsa.gov, with its dates (finding 1); the CNSA 2.0 line in `references/algorithms.md` follows it. The correction needs the H-08 verdict like every other entry.

**This is not the H-08 review.** The implementer prepared it to save the H-08 reviewer time; it is not independent and records no verdict. H-08 (C05) stays pending until a named reviewer completes [H08-REVIEW-PACKAGE.md](H08-REVIEW-PACKAGE.md). This pre-check changes nothing in the registry or the guidance.

**Method.** Each entry's source was fetched on 13 or 14 December 2026. Some fetches returned a stored copy; the retrieval time it gave is shown. Where a primary source could not be read, the fallback used is named. The comparison covers the four fields the package asks about: source and section, `requirement`, `status` and `applies_to`.

**Result values:**
- **Consistent:** the source read supports the entry as written.
- **Discrepancy:** the source read differs from the entry; the reviewer should decide whether to correct it.
- **Partly checked:** part of the entry was not confirmed from a primary source.

## Summary

| Result | Entries |
| --- | --- |
| Discrepancy | 1: `nsa-cnsa-2-faq` |
| Partly checked | 4: `nist-fips-206-status`, `nsa-pp-26-4956`, `eu-pqc-roadmap`, `cirg-statement-1` |
| Consistent | 10 |

## Findings to read first

1. **`nsa-cnsa-2-faq` cites a superseded FAQ version.**
   - **What the entry cites:** FAQ version 2.0 (April 2024, PP-24-1178), from the `/1/` copy of the URL.
   - **The current copy:** the same path with `/0/` serves version 2.1 (December 2024, PP-24-4014). Its timeframe section gives general dates, not per-category ones:
     - new NSS acquisitions CNSA 2.0 compliant by 1 January 2027;
     - equipment that cannot support CNSA 2.0 phased out by 31 December 2030;
     - CNSA 2.0 mandated by 31 December 2031;
     - all NSS quantum-resistant by 2035.
   - **What may be out of date:** the entry's "exclusive use by 2030 for software and firmware signing and traditional networking, and by 2033 for web browsers and servers, cloud services and operating systems" follows the earlier per-category table. The guidance in `references/algorithms.md` (line 112) has the same "2030 to 2033 by product category" wording.
   - **A possible later version:** one secondary source (Quantum Computing Report, December 2026) refers to a "CNSA 2.0 FAQ (v2.2)". This pre-check did not find or read a version 2.2.
   - **For the reviewer:** retrieve the current FAQ, then decide the version, the requirement text and the `algorithms.md` wording.
2. **`nsa-pp-26-4956`: the advisory PDF itself was not read.**
   - **Confirmed from the NSA press release:** the date (2 December 2026), the title and the inventory-first actions.
   - **Not on the press release:** the PP number, the curve flagging and TLS 1.3. These appear only in secondary reporting:
     - Quantum Computing Report gives the number PP-26-4956;
     - CSO Online quotes the flagging of curves other than P-384 or P-521;
     - other outlets mention TLS 1.3 and PQC certificate authorities.
   - **Date difference:** one outlet dates the advisory 1 December; the entry and the press release say 2 December.
3. **`cirg-statement-1`: the cited material is a repository folder, not papers.** The statement links a GitHub folder (`anthropics/formal-math`, `lattices`) holding a collection of mathematical results. The entry calls these "original papers". The page also gives no statement number; "Statement 1" comes from the URL. The package's open item stands: the linked material was not retrieved.
4. **`nist-fips-206-status`: the cited page does not state the status.** The presentation page only identifies the talk. Its slides (September 2025) say an initial public draft is expected soon. No published FIPS 206, draft or final, was found in searches on 13 December 2026. That supports `draft` and "not final", but the absence was not proven from a NIST listing.
5. **`eu-pqc-roadmap`: the roadmap PDF was not read.**
   - The library page gives the title and the 23 June 2025 date.
   - The European Commission's PQC policy page confirms two milestones: start by the end of 2026, and high-risk use cases by the end of 2030.
   - ENISA slides and secondary sources give 2035 for the rest.

## Entry by entry

| Entry | Source read (version or date; retrieved) | `requirement` | `status` | `applies_to` | Pre-check result and note |
| --- | --- | --- | --- | --- | --- |
| `nist-fips-203` | csrc.nist.gov/pubs/fips/203/final: Final, 13 Aug 2024 (stored copy 2026-12-13) | Matches: ML-KEM-512, 768 and 1024 | `current` matches; errata planning note 17 Nov 2025, no supersession | Not contradicted | **Consistent.** Note the errata planning note |
| `nist-fips-204` | csrc.nist.gov/pubs/fips/204/final: Final, 13 Aug 2024 (fetched 2026-12-13) | Matches; the page names no parameter sets, which the standard defines | `current` matches; planning note 31 Jul 2026 on a future minor revision | Not contradicted | **Consistent.** Note the planning note |
| `nist-fips-205` | csrc.nist.gov/pubs/fips/205/final: Final, 13 Aug 2024 (stored copy 2026-12-13) | Matches: SLH-DSA. The "suited to long-lived roots and firmware" clause is guidance, not from the page | `current` matches | Not contradicted | **Consistent** |
| `nist-fips-206-status` | NIST presentation page and slides, 25 Sep 2025 (stored copy 2026-12-13) | Supported by the slides ("initial public draft soon") | `draft` supported; no FIPS 206 publication found | Not contradicted | **Partly checked.** Finding 4 |
| `nist-ir-8547` | nvlpubs.nist.gov NIST.IR.8547.pdf: Final, October 2026; CSRC news 27 Oct 2026 (stored copy 2026-12-13) | Matches for signatures (4.1.1, Table 2), key establishment (4.1.2, Table 4), equal dates across 112 and 128 bits, ML-KEM-768 (Table 5) and HQC (2.1.2, 4.1.2). The RSA key-transport row was not legible in the extraction; 4.1.2 states the general rule | `current` matches | Matches; the report notes OMB M-26-15's earlier 2030 key-establishment date for high-value systems | **Consistent.** The CSRC record page failed to load once; the PDF was read instead |
| `nist-sp-800-227` | csrc.nist.gov/pubs/sp/800/227/final: Final, September 2025 (stored copy 2026-12-12) | Matches the publication's scope | `current` matches | Not contradicted | **Consistent** |
| `ietf-rfc-10024` | rfc-editor.org/rfc/rfc10024: Proposed Standard, August 2026 | Matches: section 4 groups; section 7 registers X25519MLKEM768 (0x11EC), SecP256r1MLKEM768 (0x11EB), SecP384r1MLKEM1024 (0x11ED) | `current` matches | Matches | **Consistent** |
| `ietf-rfc-9964` | rfc-editor.org/rfc/rfc9964: Proposed Standard, May 2026 | Matches: AKP in section 3; ML-DSA-44, 65, 87 in section 5 | `current` matches | Matches | **Consistent** |
| `nsa-cnsa-2-faq` | media.defense.gov FAQ: `/1/` path shows v2.0, April 2024; `/0/` path shows v2.1, December 2024 | Algorithm list matches. The timeframe text follows the earlier per-category table | `current` questionable for the cited version | Matches | **Discrepancy.** Finding 1 |
| `nsa-pp-26-4956` | NSA press release, 2 Dec 2026 (stored copy 2026-12-13); advisory PDF not read | Partly matches (inventory first, immediate acceleration); the curve flagging, TLS 1.3 and PQC certificate authorities come from secondary sources only | `current` matches | Matches | **Partly checked.** Finding 2 |
| `us-omb-m-26-15` | whitehouse.gov PDF: M-26-15, 24 June 2026 (stored copy 2026-12-13) | Matches section 1, including "does not apply to national security systems" | `current` matches | Matches | **Consistent.** The entry gives "June 2026"; the memo is dated 24 June |
| `eu-pqc-roadmap` | EC library page, 23 June 2025; EC PQC policy page; ENISA slides | Matches the milestones confirmed (2026, 2030); 2035 from ENISA and secondary sources | `current` matches | Matches | **Partly checked.** Finding 5 |
| `openssl-3-5` | openssl-library.org 3.5 notes: 3.5.0 on 8 Apr 2025; latest 3.5.10 on 1 Dec 2026 (stored copy 2026-12-13) | Matches: ML-KEM, ML-DSA and SLH-DSA; default keyshares X25519MLKEM768 and X25519; hybrid groups preferred | `current` matches | Matches | **Consistent** |
| `cirg-statement-1` | cirg.org/statements/1/: 30 Nov 2026 (stored copy 2026-12-13) | Matches the substance: far short of compromising ML-KEM and ML-DSA; continue the transition, highest level, hybrids, agility | `current` matches | Matches | **Partly checked.** Finding 3 |
| `gidney-2025-rsa-2048` | arxiv.org/abs/2505.15917: v1, 21 May 2025 (stored copy 2026-11-25) | Matches the abstract: under a week, under one million noisy qubits, the stated assumptions, compared with 20 million in 2019 | `current` matches | Matches; used in `references/inventory.md` line 43 for ranking only | **Consistent.** This also answers the package's QALIS section 13 question: the guidance relies on this estimate in `inventory.md` |

## What the reviewer still has to do

Every H-08 field in the package remains for the reviewer:
- the primary source;
- a requirement verdict;
- a status verdict;
- an `applies_to` verdict;
- the review date.

This pre-check points to where to look first. A finding here becomes a correction only in a reviewed commit (C05).
