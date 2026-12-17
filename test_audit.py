"""Run with python3 -IB test_audit.py beside cp-audit.sh. No root or network needed."""

import base64
import contextlib
import io
import json
from pathlib import Path
import runpy
import stat
import tempfile
import unittest
from unittest.mock import patch

module = runpy.run_path(str(Path(__file__).with_name("cp-audit.sh")))
Audit, Local, options = (module[k] for k in ("Audit", "Local", "get_options"))


class Sandbox(Local):
    """Simulated POSIX metadata, including on Windows. No real privilege bits are set."""

    def __init__(self, root):
        super().__init__(root)
        self.override = {}

    def info(self, path):
        m = super().info(path)
        plain = 0o755 if stat.S_ISDIR(m.mode) else 0o644
        return m._replace(mode=stat.S_IFMT(m.mode) | self.override.get(path, plain), uid=0, gid=0)


class Practice(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name)
        self.fs = Sandbox(d.name)
        self.put("/etc/os-release", "ID=debian\nVERSION_CODENAME=bookworm")
        self.put("/etc/passwd", "root:x:0:0::/root:/bin/sh\namy:x:1000:20::/home/amy:/bin/sh\n")
        self.put("/etc/group", "sudo:x:20:\nshadow:x:42:\n")
        self.put("/etc/shadow", "root:!:::::::\namy:!:::::::\n", 0o600)

    def put(self, path, text, mode=0o644):
        p = self.folder / path.lstrip("/")
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text(text, encoding="utf-8")
        self.fs.override[path] = mode
        return p

    def audit(self, *args):
        with patch("subprocess.run", side_effect=AssertionError("offline command")):
            self.obj = Audit(self.fs, options(list(args))).run()
        self.rows = self.obj.rows
        return {r["rule"] for r in self.rows}

    def test_missing_and_empty_are_distinct(self):
        self.put("/etc/shadow", "amy::::::::\n", 0o600)
        self.assertTrue({"EMPTY_PASSWORD", "MISSING_AUTH"} <= self.audit())
        self.assertEqual([r["detail"] for r in self.rows if r["rule"] == "EMPTY_PASSWORD"], ["amy"])

    def test_primary_group(self):
        admins = self.put("/admins", "amy\n")
        rules = self.audit("-a", str(admins), "-g", "sudo=amy")
        self.assertFalse({"UNLISTED", "MISSING"} & rules)

    def test_privileged_alias(self):
        self.put("/etc/passwd", "root:x:0:0::/root:/bin/sh\nRoot:x:0:0::/opt:/bin/sh")
        self.assertTrue({"CASE_COLLISION", "EXTRA_UID_ZERO", "DUPLICATE_UID"} <= self.audit())

    def test_freebsd_toor(self):
        self.put("/etc/passwd", "root:*:0:0::/root:/bin/sh\ntoor:*:0:0::/root:/bin/sh")
        self.put(
            "/etc/master.passwd", "root:*:0:0::0:0::/root:/bin/sh\ntoor:*:0:0::0:0::/root:/bin/sh", 0o600
        )
        self.assertIn("BSD_TOOR", self.audit())
        self.assertEqual(self.obj.os, "freebsd")
        self.assertNotIn("EXTRA_UID_ZERO", self.audit())
        self.put(
            "/etc/master.passwd", "root:*:0:0::0:0::/root:/bin/sh\ntoor::0:0::0:0::/root:/bin/sh", 0o600
        )
        self.assertIn("EXTRA_UID_ZERO", self.audit())

    def test_hidden_rule_and_redaction(self):
        self.put("/etc/sudoers.d/lab", "amy ALL=(ALL) NOPASSWD: /opt/do-not-echo")
        self.put("/etc/shadow", "root:secret-placeholder:::::::\namy:!:::::::", 0o600)
        self.assertIn("PASSWORDLESS_RULE", self.audit())
        for token in ["secret-placeholder", "do-not-echo"]:
            self.assertNotIn(token, json.dumps(self.rows))

    def test_deb822(self):
        f = "/etc/apt/sources.list.d/test.sources"
        text = "Types: deb\nURIs: https://example.invalid\nSuites: bookworm bookworm-security\n"
        self.put(f, text + "Enabled: no\n")
        self.assertIn("SECURITY_REPO", self.audit())
        self.put(f, text)
        self.assertNotIn("SECURITY_REPO", self.audit())

    def test_mint_base(self):
        self.put("/etc/os-release", "ID=linuxmint\nUBUNTU_CODENAME=jammy\nVERSION_CODENAME=vanessa")
        self.put("/etc/apt/sources.list", "deb https://example.invalid jammy-security main")
        self.assertNotIn("SECURITY_REPO", self.audit())

    def test_multi_port(self):
        self.put("/etc/ssh/sshd_config", "Port 22\nPort 2222\nPermitRootLogin no")
        self.put("/etc/ssh/sshd_config.d/test.conf", "PermitRootLogin yes")
        self.assertIn("SSH_TEXT", self.audit())
        self.assertEqual({r["detail"] for r in self.rows if r["rule"] == "SSH_PORT"}, {"22", "2222"})

    def test_shared_key(self):
        key = "ssh-ed25519 " + base64.b64encode(b"fake-key-for-test-only-1234567").decode()
        for home in ("/root", "/home/amy"):
            self.put(home + "/.ssh/authorized_keys", key + " " + home)
        self.assertIn("REUSED_LOGIN_KEY", self.audit())
        self.assertNotIn(key, json.dumps(self.rows))

    def test_startup_chain(self):
        self.put("/opt/lab/worker", "sample", 0o777)
        for tag in ("one", "two"):
            self.put("/etc/cron.d/" + tag, "@daily root /opt/lab/worker")
        self.assertTrue({"SHARED_STARTUP", "STARTUP_TRUST"} <= self.audit())

    def test_copied_shell_simulated(self):
        self.put("/bin/sh", "inert test string")
        self.put("/usr/local/bin/something", "inert test string", 0o4555)
        self.assertIn("SETUID_SHELL", self.audit())
        self.assertNotIn("SETUID_SHELL", self.audit("-f"))

    def test_package_mismatch(self):
        self.put("/usr/bin/sudo", "inert test string", 0o4755)
        self.put("/var/lib/dpkg/info/sudo.md5sums", "0" * 32 + "  usr/bin/sudo")
        self.assertIn("PACKAGE_MISMATCH", self.audit())

    def test_restrictive_mode_not_loosened(self):
        self.put("/etc/shadow", "root:!:::::::", 0o400)
        self.put("/etc/ssh/ssh_host_test_key", "placeholder", 0o640)
        self.audit()
        self.assertNotIn("/etc/shadow", self.obj.plan)
        self.assertEqual(self.obj.plan["/etc/ssh/ssh_host_test_key"]["new"], 0o600)

    def test_report_and_drift(self):
        self.put("/etc/hosts", "127.0.0.1 a")
        self.audit()
        previous = self.folder.parent / (self.folder.name + "-test.json")
        self.obj.a.json = str(previous)
        with contextlib.redirect_stdout(io.StringIO()):
            module["summary"](self.obj)
        self.addCleanup(previous.unlink)
        with self.assertRaises(FileExistsError):
            module["persist"](str(previous), {})
        self.put("/etc/hosts", "127.0.0.1 b")
        self.audit("--compare", str(previous))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            module["summary"](self.obj)
        self.assertIn("CONFIG changed  /etc/hosts", out.getvalue())

    def test_argument_guards(self):
        for argv in (
            ["--root", "/", "--apply"],
            ["--root", "/", "--undo", "test"],
            ["--kernel"],
            ["-c", "demo;false"],
        ):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                options(argv)


if __name__ == "__main__":
    unittest.main(verbosity=2)
