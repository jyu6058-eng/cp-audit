# CP Audit 1.2 · Automatic README checks

> **Newer scripts:** for practice, use [cyberpatriot-script-tests](https://github.com/jyu6058-eng/cyberpatriot-script-tests) instead.
> It has tested Linux (Mint 21, Debian 12, Ubuntu 22.04 and 24.04) and FreeBSD 14 scripts. This repository is an older, separate version
> without those fixes. **Practice only**: the CyberPatriot rules do not allow AI-made scripts in competition rounds.

**Copy `cp-audit.sh` into the practice VM.** On a live guest, one command discovers the local scenario, compares the three lists it can identify and runs the host audit. No prompts, account lists or package installation steps are required to start. The default run makes no hardening changes.

| Guest | Command from the directory holding the file |
|---|---|
| Linux Mint or Debian | `sudo sh cp-audit.sh --all` |
| FreeBSD, root console | `sh cp-audit.sh --all` |
| FreeBSD, standalone edition | `sh cp-freebsd.sh --all` |

Each row is an alternative. The FreeBSD paths use the same native reader and audit, with no Python or Bash requirement. Live Linux also runs the expanded Bash playbook and includes its review items in the main report. All modes use private scratch files and may leave normal logs and access-time updates.

## What the reader does

1. It searches for local README files in common locations, including user desktops, Documents and home directories, `/root`, the filesystem root and selected application folders. It also examines local document references in README desktop shortcuts. It never launches a shortcut, opens a browser, downloads a page or runs README commands.
2. It reads text, Markdown and HTML lists, including conventional single-column lists and login-first tables. On systems with `pdftotext` installed locally, it also tries PDFs that have selectable text. It skips unsupported files, remote links, scanned images and symlinks. It does not perform OCR.
3. It looks for clearly labeled sections such as **Authorized Administrators**, **Authorized Users** and **Critical Services**. It preserves login case, handles common password labels and annotations, maps familiar names such as OpenSSH and Apache to guest service names, and deduplicates entries.
4. It prints the source and proposed lists. Check `README_SOURCE`, `README_USERS`, `README_ADMINS` and `README_SERVICES` before acting. The report uses `MISSING` and `UNLISTED` to show differences and `SERVICE` for observed service status. These observations never authorize account deletion, password changes or service removal.

For example, a local document like this needs no additional files.

```text
Authorized Administrators:
    ava (you)
Authorized Users:
    sam
    tracy
Critical Services:
    OpenSSH
    Apache Web Server
```

With that scenario, `ava` should be in the admin group. The main audit counts admins as authorized users. A missing `tracy` or an unlisted account appears for review. It checks `ssh` and `apache2` on Linux, or `sshd` and `apache24` on FreeBSD.

## When a list is uncertain

| Finding | Meaning |
|---|---|
| `README_MISSING` or `README_FORMAT` | No usable scenario or unsupported format. General checks continue. |
| `README_SECTION` | A category was absent. An explicitly empty section marked “None” is handled separately. |
| `README_CONFLICT` | Copies disagree. The affected automatic comparison is withheld while the other categories remain available. |
| `README_AMBIGUOUS` | Repeated or unclear account entries. Check the original document. |
| `README_PARTIAL` | Only recognized services were checked. Verify the remaining application or protocol names. |
| `README_OVERRIDE` | A command-line value has priority for that category. |

Free-form instructions, unusual layouts, hidden content, multiple columns, and misleading local files can cause errors. The reader cannot prove a README is genuine or complete. Keep reports private. It recognizes common password annotations, but a value formatted as a bare login can be mistaken for an account. Review the original for forensic questions, exceptions, required software, protected files and service dependencies.

The automatic search is bounded to 32 distinct files, 64 matches and 750 immediate home or application directories. The text limit is 2 MiB. PDFs are limited to 8 MiB before extraction. If necessary, select a single file with `--readme /absolute/guest/path` or disable scenario discovery with `--no-readme`. For a mounted image, paths supplied to `--readme` start at that image’s root. Existing `-u`, `-a` and `-c` options override only the corresponding detected list. These switches apply to the main audit.

```sh
sh cp-audit.sh --readme "/home/ava/Desktop/Read Me.html" --all
sh cp-audit.sh --root /mnt/lab --readme /home/ava/Desktop/README.txt --all
```

## Running in VMware

1. Use an isolated practice copy. Take a snapshot, read the scenario README, preserve evidence and keep a working guest console open. Use this AI-assisted material for practice only.
2. Copy the file with its original Unix line endings into a trusted directory inside the guest. Do not run as root from a writable shared folder. Open a guest terminal in that directory. The `sh` command does not require setting an executable bit.
3. Run the appropriate command above. For full access, use `sudo sh cp-audit.sh --all` on Mint or Debian. On FreeBSD, use your authorized root console, or `su -` and then give the absolute path to the script. If you are already root and the standalone script is in `/root`, use the following.

```sh
sh /root/cp-freebsd.sh --all --json /root/before.json -o /root/before.txt
```

The same commands work with `cp-audit.sh` when that is the file you copied. Keep reports private, use new names and store them on the guest filesystem. Reports can include login names, paths, services, addresses and configuration fingerprints. The default output skips some low-priority lines. Use `--all` to see them. A partial audit can run without root. Treat skips as unknowns.

## What changed

* The standalone FreeBSD edition runs entirely with `/bin/sh` and base tools such as `awk`, `find`, `stat`, `getfacl`, `sysctl` and `sha256`. There is no Python, Bash, pip or pkg installation step. If an installed pkg binary and a local package database exist, the live audit can inspect them. Otherwise it records a skipped check.
* The universal launcher selects this same code on FreeBSD. The default Mint and Debian engine uses Python 3.8 or later with the standard library. Use `sh` so the guest selects the correct engine.
* The supplied Bash source now runs as part of the default live Linux audit. Its application, desktop, package and service warnings appear as `PLAYBOOK` review rows. The main engine compares the detected accounts. Use `--core-only` to skip the expanded pass. A separate `--playbook` entry point retains the Bash report format. It requires Bash and common Linux tools. Two optional checks can use Python. It parses OS metadata as data and avoids the original live package simulation and database connections. As with all guest-side scripts, it depends on trusted local tools.
* For quick checks use `-f`. It skips expensive checks such as extended file scans and package verification. `-n` selects plain text, already the default in the main audit. `-o FILE` saves the pre-change text. `-r DIR` is the short form of `--root DIR` in the main audit. For help use `sh cp-audit.sh --help` or `sh cp-audit.sh --playbook -h` on Linux.

## Understanding the main audit

| Label | Next step |
|---|---|
| HIGH | Inspect first. A heuristic can flag something legitimate. Preserve the evidence. |
| FIX | Check the exact old and proposed octal permissions. Automatic changes require an explicit command. |
| REVIEW | Check against the scenario. An installed tool, service, shared key or write permission may be intentional. |
| SKIP | The audit could not verify this item. Check privileges and available tools. |
| INFO | Use this inventory to verify users, services and ports. |

Manual overrides are optional. To replace both discovered account lists, supply `users.txt` with ordinary users and `admins.txt` with administrators. Use one case-sensitive login per line. Keep passwords out. Supply both files together. Users in the admin list count as authorized. Supply group membership and critical services with the exact names in the README.

```sh
sh cp-freebsd.sh -u users.txt -a admins.txt -g editors=ann,lee -c sshd,nginx --all
sudo sh cp-audit.sh -u users.txt -a admins.txt -g editors=ann,lee -c ssh,apache2 --all
```

Replace the examples with the actual requirements. Repeat `-g` for multiple groups. The main checks use local account files, the usual UID range 1000–65533, and sudo on Linux or wheel on FreeBSD. Both primary and supplemental groups count. Check external directories, special service accounts, sudoers and doas separately. An rc flag and a process name do not establish application health.

For the original detailed Bash format on a live Linux practice VM, use this optional command. The standalone Bash mode can discover lists automatically and is also available if the main Linux interpreter is missing. The original playbook convention for `-u` is a list of **all** allowed users, including admins. Pass `--playbook` first. It accepts `-a`, `-u`, `-c`, `-o`, `-n`, `-f` and `-h`. It always saves a new report. Its default is `./cp-audit-report.txt`.

```sh
sudo sh cp-audit.sh --playbook -n -o /root/playbook.txt
```

## Optional changes and rollback

Inspect the report and each writable startup file before changing permissions. A corrected mode can make a previously ignored job eligible to run. Test from a snapshot. In a root console with the script in the current directory, choose **one** command after reviewing the plan. Substitute `cp-audit.sh` for the universal file.

```sh
sh cp-freebsd.sh --apply
sh cp-freebsd.sh --apply --kernel
```

* `--apply` computes a fresh plan and tightens selected root-owned account databases, private host keys, startup files, service configurations and directories. It can add the sticky bit to a world-writable `/tmp` or `/var/tmp`. It does not edit user lists, reset passwords, remove software, delete files, change firewall rules or restart services. Those decisions require the scenario.
* `--kernel` additionally sets the listed runtime values until reboot. Review these carefully on routers and service hosts. No sysctl configuration files are rewritten.
* Changes are checked and recorded under `/root/.cp-audit`. Save the printed run ID. FreeBSD checks file identity, timestamp, owner, mode, hard links, parent permissions and access lists. It accepts ordinary POSIX and standard three-entry FreeBSD ZFS access lists. Unusual ACLs require review. It records verified changes separately and skips changed files on undo.
* A run can partially succeed. Exit 0 means the operation completed, even if the report contains findings. Exit 2 indicates a usage or operation error. Exit 3 indicates a partial change or conflict. Check all messages. A journal does not replace a snapshot. Undo can restore insecure modes and cannot recover changed contents. After an interruption inspect the journal, lock and last attempted change before proceeding.

Use the same guest and version for rollback, preferably in the same boot. Replace `RUN_ID` with the printed value. FreeBSD versions 1.1 and 1.2 use native TSV journals. Retain the prior script if you need to undo a 1.0 FreeBSD run.

```sh
sh cp-freebsd.sh --undo RUN_ID
sh cp-freebsd.sh --all --compare /root/before.json --json /root/after.json
```

`--json` and `-o` capture the audit before any changes in the same invocation. Repeat the same version, options, lists and service profile for comparison. If the README changes the detected lists, capture a new baseline. Keep native JSON as generated. `CONFIG` lines identify changed fingerprints. A missing observation can also reflect a skipped check. Verify required services from a client and log in from a second console before ending the original session.

## Offline inspection

Use a trusted rescue guest and a static read-only filesystem mount, including home and any required separate datasets. Put reports and scripts outside that tree. These commands accept mounted directories. Extract or mount VM disks separately.

```sh
sh cp-freebsd.sh --root /mnt/lab --all --json /root/bsd-disk.json
sudo sh cp-audit.sh --root /mnt/lab --all --json /root/linux-disk.json
```

The native FreeBSD edition requires a FreeBSD tree. Offline audits refuse changes and avoid running image programs. They cannot inspect live sockets, services, effective SSH settings or the running kernel. Scans have depth, file type, size and sample limits. Static checks do not resolve every include, expansion or precedence rule. Local package databases and utilities may themselves be altered. Validate important findings against independent trusted sources.

## How to investigate the extra checks

| Finding | What it adds without a README |
|---|---|
| SETUID_SHELL | Compares a root setuid file to available shells by SHA-256, even if renamed. Verify provenance and preserve a copy before containment. |
| SHARED_STARTUP | Groups references from distinct startup files to the same executable. Check every trigger to understand why a change comes back. |
| STARTUP_TRUST | Examines ownership and write access along a referenced path. A replaceable directory can undermine a protected file. |
| REUSED_LOGIN_KEY | Detects shared public key material across local accounts even with different key comments. Confirm intended key ownership. |
| PROCESS_IMAGE | Flags Linux processes still using deleted, memory-backed or temporary executables. Check legitimate upgrades before drawing conclusions. |
| CONFIG in comparisons | Finds configuration changes between two runs even when individual settings look ordinary. No raw file bodies in reports. |
| DISGUISED_FILE | Compares selected image and text extensions to archive, document and executable signatures. |
| SYSCTL_CONFLICT | Highlights contradictory persistent settings. Compare with live values and locate the effective override. |
| HOME_WORLD_WRITE | Groups exposed files by home directory so a large tree cannot bury other findings. The count includes the first example. |
| BSD_TOOR | Separates a locked conventional FreeBSD alias from an unexplained duplicate UID 0 account. Verify alternate login paths. |

## Reproduce the checks

To reproduce the 14 scenario checks use `sh test_scenario.sh ./cp-audit.sh` from Linux or FreeBSD. On FreeBSD you can also use `sh test_scenario.sh ./cp-freebsd.sh`.

On FreeBSD, run either additional test command in the unpacked folder. Both use base tools and temporary offline examples. They never invoke live remediation.

```sh
sh test_freebsd.sh ./cp-freebsd.sh
sh test_freebsd.sh ./cp-audit.sh
```

For the portable Linux engine, run `python3 -IB test_audit.py`. Administrator rights are unnecessary for these fixture tests. The separate live apply and undo tests are described in `TEST-RESULTS.md`.

## File integrity

The ZIP includes `SHA256SUMS`. Compare a copied file with its recorded SHA-256 using `sha256 -q cp-freebsd.sh` on FreeBSD or `sha256sum cp-audit.sh` on Linux. Keep the trusted copy of the checksums separate from the guest.
