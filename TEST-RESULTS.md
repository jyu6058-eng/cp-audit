# CP Audit 1.2 · Verification

The current build ran in isolated QEMU virtual machines with no network interface. These tests use controlled files and disposable environments. They do not measure competition scores.

| Environment | Results for 1.2 |
|---|---|
| FreeBSD 15.1-RELEASE | Both `cp-freebsd.sh` and `cp-audit.sh` passed the same 14 scenario cases. The standalone edition passed 15 earlier FreeBSD checks. A live audit through the universal file read the desktop README and checked the expected users, wheel membership, sshd and apache24. No Bash or Python package was added. |
| Debian 12 minimal guest | All 14 scenario cases and 15 portable tests passed. A live audit followed a local HTML reference in a desktop launcher. The combined report contained README results and the supplemental Linux playbook summary. The separate Bash entry point also read the scenario. |
| Linux Mint fixture | The Debian guest audited a mounted-directory simulation identifying itself as Mint 22.3. Poppler `pdftotext` extracted the sample PDF’s lists. The report contained the expected student administrator, missing user and two services. The labeled test password did not appear. |

The earlier Debian fixture lacked `/dev/fd`, which caused process substitution errors in Bash. The final test environment provides that standard path. The combined audit reports a skip when the Bash environment is unavailable.

## What the 14 scenario cases cover

1. No README and no inferred account policy.
2. Text lists, repeated names, labeled password annotations and service aliases.
3. Matching copies on multiple desktops.
4. Conflicting user lists with consistent administrator and service sections.
5. Explicit in-image selection of one README.
6. Markdown headings and bullets.
7. Manual overrides for each list.
8. Disabling discovery.
9. HTML through a local desktop shortcut with an inert command sentinel.
10. A symbolic link leading outside the offline tree.
11. HTML tables, multiline password cells and script text.
12. Windows line endings, inline names, annotations and service aliases.
13. Unclear account data and a partially recognized service list.
14. Explicitly empty lists.

The PDF and live guest passes are additional tests. The FreeBSD base system can read plain text and HTML independently. FreeBSD PDF extraction with a locally installed converter was not separately exercised. No full Mint desktop, VMware application, live scoring service or finals benchmark was run for 1.2. The older practice images were not rescanned for this release. Custom applications, unusual README layouts and prose-only policies require review.

## Historical guest results · v1.1 only

| Environment | Verified result |
|---|---|
| FreeBSD 14.5-RELEASE, disposable memory filesystems | 15 of 15 offline checks passed with each script. The live audit left the fixture unchanged. The universal script applied and verified five changes. The standalone script reversed all five. |
| FreeBSD 15.1-RELEASE, disposable ZFS dataset and memory filesystems | 15 of 15 offline checks passed with each script. The same five live changes and reversals succeeded. An additional file with an explicit named ACL was marked for manual review. Its ACL remained unchanged. |
| Debian 12 minimal guest | The universal launcher passed its default audit, private text output and 15 portable tests. The embedded Bash playbook passed fast and full audits, accepted a custom filename and refused to replace an existing report. Fixture hashes and permissions were unchanged after the read-only tests. The default engine tightened and restored two file modes. |
| Portable test suite on Windows | All 15 tests passed using a simulated filesystem, including Linux Mint release handling. |

The first Debian VM reached its overall 230-second harness limit during the final full playbook pass. A separate Debian boot with the identical script completed that pass, produced a report with a summary and exited successfully.

### What was verified on FreeBSD

* The boot environments reported neither interpreter on the search path. No third-party packages were added. The standalone source contains no Python code. Its exact bytes are included in the universal script.
* A live audit reported a writable rc.d fixture at 0666 and a shared temporary directory at 0777. Apply tightened them to 0644 and 1777. With the optional kernel flag it changed three runtime values for IPv4 and IPv6 redirects. Rollback restored all five. Hard-linked files were left alone.
* A second apply was followed by an edit to the rc.d fixture. Undo skipped the edited file and returned a conflict status. JSON reports were decoded separately and checked against the recorded plans and counts.
* The offline tests covered locked toor, primary group membership, SSH ports and fragments, links leaving the image, configuration text treated as data, sensitive-field redaction, repeated login keys, shared startup targets, disguised files, private reports, change comparison, group mismatches, UID and case collisions, missing and empty password fields, refused offline changes, inconsistent profiles, original short flags, contradictory settings and unchanged offline permissions.

These are controlled tests, with limited services and package databases. A finding indicates something to inspect. No test measured points or confirmed production service availability. Version 1.1 was not run on a full Mint desktop or on the earlier practice disks. The previous LolmeBSD public download returned 404 when checked again.

## Earlier practice evidence · v1.0 only

Three practice filesystems were mounted read-only and inspected with `--root` without account or service lists. These observations came from the original independent implementation. The new native FreeBSD engine and the supplied Bash playbook were added later. The counts below should not be interpreted as results for 1.1.

### Earlier results by image

| Practice image | High | Proposed modes | Review | Skipped | Info | Entries walked |
|---|---:|---:|---:|---:|---:|---:|
| [1984](https://cypat.s3.us-west-1.amazonaws.com/1984.zip) · Mint 22.3 | 4 | 0 | 35 | 1 | 39 | 12,814 |
| [Bloons TD 6](https://drive.google.com/file/d/1-QN2GjowfgRHPnI9JibqwZiyx-mGgCzT/view) · Debian 10 | 0 | 0 | 30 | 1 | 42 | 7,687 |
| [LolmeBSD](https://drive.google.com/file/d/1F4jtL5BvQDi8edFN-kt4s66sHX66h3GE/view?usp=sharing) · FreeBSD 15.1 | 20 | 1 | 47 | 2 | 43 | 4,532 |

Each offline run skipped live state as one category. FreeBSD also skipped the live pkg check. Entries walked counts the extended scan, not the total number of files in the image. Two alerts may describe the same issue.

### 1984

* Found an extra UID 0 account. The duplicate UID and extra UID 0 checks both identify this condition.
* Flagged the mode and extended ACL on `/usr/bin/sudo`.
* Followed a systemd unit link to a nonstandard mail service definition under /opt and flagged a command on line 6. Correlated three startup files referencing the same script.
* Read 2,130 installed package records and checked 84 selected package file hashes. File-based kernel findings included disabled address randomization. A live check is required for the running value.

### Bloons TD 6

* Found SSH configured for port 4200, a GDM automatic login setting, game and packet analysis packages, and five Firefox preference lines to review.
* Detected no matching enabled security suite for the release. The review items need scenario context. Zero high-priority findings does not mean this VM was secure.
* Read 1,669 installed package records and checked 74 selected package file hashes.

### LolmeBSD

* Mounted the active VMware snapshot chain and ZFS root and home datasets using a clean FreeBSD 15.1 environment. Detected two differently named root setuid executables with content identical to /bin/sh.
* Flagged world-writable /etc/pwd.db, a case-only account-name collision and an explicit syslogd disable setting. Grouped 494 writable home entries by account.
* Identified a locked conventional toor record as informational. The script checks the password field and cannot rule out other access methods.

### Earlier controlled change tests

| Environment | Verified behavior |
|---|---|
| Debian 12 kernel and minimal Debian userspace with seeded files | Default audit preserved the test mode. Apply with kernel settings verified 10 file or directory modes and 7 runtime values. Repeating the same command produced no eligible changes. A comparison found 17 observations no longer present. Undo verified all 17 reversals. |
| Debian conflict case | After a second permission run, one cron fixture was edited. Undo restored the other 9 changes, skipped the edited file and returned a conflict status. |
| FreeBSD 15.1 boot environment with Python 3.12 and disposable memory filesystems | The v1.0 launcher used Python for its audit. The tool verified the sticky bit on /tmp plus 3 runtime values and successfully undid all 4. The practice disk was kept separate and read-only. |

The portable tests cover missing versus empty passwords, primary group membership, case collisions, locked and unlocked FreeBSD aliases, sudo rule detection and redaction, disabled deb822 sources, Mint base suites, multiple SSH ports, shared public keys, startup trust, simulated shell duplicates, package mismatch, restrictive modes, configuration drift, report overwrite protection and command-line guards.


### Source and build identification

The [Linux and FreeBSD practice catalog](https://docs.google.com/spreadsheets/d/1cdVHtk4w5JDJCYy-EO2_ycr0ZqMgUyjFOVDn5Y8eGVw/edit?gid=735920429#gid=735920429) and [MHS resources](https://docs.google.com/spreadsheets/d/1zbcxgpPGCF_A6fjg5VWWmtQ7fMPkUmmH-iVaDR37KJc/htmlview#gid=1105509998) were used to select the earlier disks. The [playbook](https://claude.ai/artifact/QJMBQ8PRnJkevzQsr6LHhs) and [toolkit](https://cp-toolkit.pages.dev/) supplied checklist context. Version 1.1 includes an adaptation of the Bash source supplied separately by the user.

| File | SHA-256 |
|---|---|
| User-supplied Bash source | `11ad4c8b1eedd7f29745e2a681ada0b87bd605ad55e196c8c95138a95652791c` |
| Prior v1.0 launcher | `0d63266bb77e2b36426fa6d3d61e029ccfa73441883c5c1a71a744ba5338714d` |
| v1.1 cp-freebsd.sh | `d7808c9bbe4b0124f6b3c914b4e90d690c297b44a24b787c723418a7c1048f87` |
| v1.1 cp-audit.sh | `bd3a626b8a3f18c85472ff97e8d6f495f84923fc074518e0feae123935e9e518` |
| v1.2 cp-freebsd.sh | `fc83ed6a29bf4ba7b732621db0e2e8ae9c9b4500303c8327a9689bb1404beb7d` |
| v1.2 cp-audit.sh | `d3f9fcf9a5aab5b858bcdc9c506cb89ba4a1c258f06329dec03f8eecba7e217d` |
