"""Exercise the PPMd-patched EXE and the PowerShell CLI on Windows x64."""
import argparse
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from benchmark_compression import build_fixtures, manifest, measure, run_command, write_json
from setup_compression import HERE, PATCHED_NAME, PATCHED_SHA, patch_binary
from topic06_common import ORIGINAL_SHA, require, sha256


def verify_direct(lab, logs, original, patched, source):
    expected = manifest(source)
    configs = {
        "original-default": (original, []),
        "original-ppmd5": (original, ["-m0=PPMd", "-mx=5"]),
        "original-ppmd9": (original, ["-m0=PPMd", "-mx=9"]),
        "original-copy": (original, ["-mx=0"]),
        # A method parameter without -m0 creates method slot 0 with an empty name. SetMainMethod
        # fills that name with LZMA2 before the patched empty-list branch, so the patch is bypassed.
        "original-md": (original, ["-md=1m"]),
        "patched-default": (patched, []),
        "patched-m0": (patched, ["-m0=LZMA2"]),
        "patched-mx": (patched, ["-mx=9"]),
        "patched-copy": (patched, ["-mx=0"]),
        "patched-md": (patched, ["-md=1m"]),
    }
    rows = {name: measure(lab, logs, original, source, name, exe, options, expected)
            for name, (exe, options) in configs.items()}
    pairs = {
        "patched-default": ("original-ppmd5", "PPMD"),
        "patched-m0": ("original-default", "LZMA2"),
        "patched-mx": ("original-ppmd9", "PPMD"),
        "patched-copy": ("original-copy", "Copy"),
        "patched-md": ("original-md", "LZMA2:20"),
    }
    for name, (reference, method) in pairs.items():
        row = rows[name]
        row["matches_reference"] = row.get("archive_sha256") == rows[reference].get("archive_sha256")
        row["expected_method"] = method
        row["reference"] = reference
        row["verified"] &= row["matches_reference"] and (row.get("method") or "").startswith(method)
    return rows


@contextmanager
def exclusive_read_lock(path):
    # Force a real reproducible failure for every 7za process without altering either EXE.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = create(str(path), 0x80000000, 0, None, 3, 0, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        kernel.CloseHandle(handle)


def run_with_candidate_collision(command, lab, temp, log):
    # Insert a directory at the second archive's path while the baseline is compressing.
    # The EXEs, sources, initial arguments and production script are the same as a normal run.
    env = dict(os.environ, TMP=str(temp), TEMP=str(temp))
    injected = False
    with subprocess.Popen(list(map(str, command)), cwd=lab, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as process:
        while process.poll() is None and not injected:
            for work in temp.glob("topic06-compress-*"):
                try:
                    (work / "candidate-2.7z").mkdir()
                    injected = True
                    break
                except (FileExistsError, FileNotFoundError):
                    continue
            if not injected:
                time.sleep(0.01)
        output, _ = process.communicate(timeout=180)
    log.write_text(subprocess.list2cmdline(list(map(str, command))) +
                   f"\nExit code: {process.returncode}\nInjected directory at candidate-2.7z: {injected}\n\n" + output,
                   encoding="utf-8")
    require(injected, "Did not intercept the second candidate archive path.")
    return process.returncode, output


def verify_cli(lab, logs, original, fixtures, powershell, binaries):
    outputs = lab / "Kết quả nén"
    outputs.mkdir()
    temp = lab / "fault-injection-temp"
    temp.mkdir()
    prefix = [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", HERE / "Compress-Topic06.ps1"]
    rows = {}

    def check_case(name, source, output, expected_winner=None, expected_error=None, inject=False,
                   expected_detail=None, link_check=None):
        prior = sha256(output) if output.is_file() else None
        expected = manifest(source) if source.exists() and not expected_error else None
        command = [*prefix, "-Source", source, "-Output", output, "-BinaryDirectory", binaries]
        log = logs / f"{name}-cli.txt"
        if inject:
            code, text = run_with_candidate_collision(command, lab, temp, log)
        else:
            result, _ = run_command(command, lab, log)
            code, text = result.returncode, result.stdout + result.stderr
        leftovers = [str(p.relative_to(lab)) for pattern in ("topic06-compress-*", ".topic06-*.tmp")
                     for p in lab.rglob(pattern)]
        row = {"exit_code": code, "leftovers": leftovers}
        if expected_error:
            row.update(expected_message=expected_error, message_found=expected_error in text,
                       destination_untouched=sha256(output) == prior if prior else not output.exists())
            if expected_detail:
                row.update(expected_detail=expected_detail, detail_found=expected_detail in text)
            row["verified"] = (code == 1 and row["message_found"] and row["destination_untouched"] and
                               not leftovers and row.get("detail_found", True))
        elif code == 0 and output.is_file():
            with tempfile.TemporaryDirectory(prefix="restore-", dir=lab) as extracted_dir:
                extracted = Path(extracted_dir)
                result, _ = run_command([original, "x", "-sccUTF-8", f"-o{extracted}", "--", output],
                                        lab, logs / f"{name}-extract.txt")
                restored = extracted / source.name
                try:
                    actual = manifest(restored) if restored.exists() else {}
                except OSError:
                    actual = {}  # For example a restored link whose target is missing.
                if link_check:
                    link_name, link_target = link_check
                    restored_link = restored / link_name
                    restored_target = os.readlink(restored_link) if restored_link.is_symlink() else None
                    row.update(restored_link_target=restored_target,
                               link_preserved=restored_target == link_target and restored_link.exists())
                source_after = manifest(source)
                if source.is_dir() and output.is_relative_to(source):
                    source_after.pop(output.relative_to(source.parent).as_posix(), None)
                match = actual == expected and [p.name for p in extracted.iterdir()] == [source.name]
                write_json(logs / f"{name}-manifest.json", {"matches": match, "source": expected, "extracted": actual})
            sizes = {label: int(count) for label, count in re.findall(
                r"(?m)^(Original default|Patched default|PPMd Ultra)\s+\S.*?\s+(\d+)\s+PASS\s*$", text)}
            selected = re.search(r"Selected (Original default|Patched default|PPMd Ultra) \(", text)
            winner = selected.group(1) if selected else None
            match = match and result.returncode == 0
            row.update(winner=winner, archive_bytes=output.stat().st_size, candidates=sizes,
                       baseline_bytes=sizes.get("Original default"), extract_exit_code=result.returncode,
                       paths_and_sha256_match=match, source_unchanged=source_after == expected,
                       candidate_failure_observed=inject and bool(re.search(r"Patched default\s+-\s+Create failed \([1-9]\d*\)", text)))
            row["verified"] = (match and row["source_unchanged"] and not leftovers and
                               winner is not None and (expected_winner is None or winner == expected_winner) and
                               len(sizes) == (2 if inject else 3) and
                               row["archive_bytes"] == sizes.get(winner) == min(sizes.values()) and
                               (not inject or row["candidate_failure_observed"]) and
                               row.get("link_preserved", True))
        else:
            row["verified"] = False
        rows[name] = row
        print(name, row, flush=True)

    single = fixtures["fixture64"].with_name("@ Bản ghi 64 MiB.txt")
    fixtures["fixture64"].rename(single)
    check_case("single-text", single, outputs / "Tệp lớn.7z", "PPMd Ultra")
    text_tree = fixtures["text-logs"]
    nested = text_tree / "Bản sao.7z"
    check_case("unicode-tree-output-inside", text_tree, nested, "Patched default")
    if nested.exists():
        nested.rename(outputs / nested.name)
    check_case("precompressed-zip", fixtures["compressed-zip"], outputs / "Tệp ZIP.7z", "Original default")
    check_case("missing-source", lab / "Không tồn tại.txt", outputs / "Missing.7z",
               expected_error="Source file or directory does not exist")
    existing = outputs / "Existing.7z"
    existing.write_bytes(b"existing destination")
    check_case("existing-output", single, existing, expected_error="Output already exists")
    after_failure = text_tree / "Sau lỗi.7z"
    check_case("one-candidate-fails", text_tree, after_failure, "PPMd Ultra", inject=True)
    if after_failure.exists():
        after_failure.rename(outputs / after_failure.name)
    locked = lab / "Locked.txt"
    locked.write_bytes(b"contents held with an exclusive sharing mode")
    with exclusive_read_lock(locked):
        check_case("all-fail-locked", locked, outputs / "Locked.7z", expected_error="No valid archive")
    check_link_cases(lab, outputs, rows, check_case)
    return rows


def check_link_cases(lab, outputs, rows, check_case):
    # Only relative targets inside the source can be relocated when 7-Zip stores links (-snl).
    links = lab / "Liên kết"
    external = links / "Ngoài nguồn" / "external.txt"
    external.parent.mkdir(parents=True)
    external.write_text("data outside the source\n", encoding="utf-8")
    absolute_outside = links / "Tuyệt đối ra ngoài"
    absolute_inside = links / "Tuyệt đối vào trong"
    escape = links / "Tương đối ra ngoài"
    inside = links / "Tương đối hợp lệ"
    for root in (absolute_outside, absolute_inside, escape, inside):
        root.mkdir()
        (root / "Ghi chú.txt").write_text("tệp thường trong nguồn\n", encoding="utf-8")
    for root in (absolute_inside, inside):
        (root / "target.txt").write_text("target inside the source\n", encoding="utf-8")
    names = ("link-absolute-outside", "link-relative-escape", "link-relative-inside", "link-absolute-inside")
    try:
        os.symlink(external, absolute_outside / "outside link.txt")
        os.symlink(absolute_inside / "target.txt", absolute_inside / "absolute inside link.txt")
        os.symlink(os.path.relpath(external, escape), escape / "escape link.txt")
        os.symlink("target.txt", inside / "inside link.txt")
    except OSError as error:
        # Creating symlinks needs Developer Mode or an elevated shell on Windows.
        for name in names:
            rows[name] = {"verified": False, "error": f"Cannot create a symbolic link: {error}"}
            print(name, rows[name], flush=True)
        return
    message = "Source contains links with absolute targets or targets outside the source"
    check_case(names[0], absolute_outside, outputs / "Tuyệt đối ra ngoài.7z", expected_error=message,
               expected_detail="outside link.txt -> ")
    check_case(names[1], escape, outputs / "Thoát ra.7z", expected_error=message,
               expected_detail="escape link.txt -> ")
    check_case(names[2], inside, outputs / "Tương đối.7z", link_check=("inside link.txt", "target.txt"))
    check_case(names[3], absolute_inside, outputs / "Tuyệt đối vào trong.7z", expected_error=message,
               expected_detail="absolute inside link.txt -> ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--binary-directory", type=Path, default=HERE / "bin")
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--powershell", type=Path, default=Path(os.environ.get("SystemRoot", r"C:\Windows")) /
                        "System32/WindowsPowerShell/v1.0/powershell.exe")
    args = parser.parse_args()
    evidence = args.evidence_dir.resolve()
    evidence.mkdir(parents=True)
    direct_logs = evidence / "direct"
    cli_logs = evidence / "cli"
    direct_logs.mkdir()
    cli_logs.mkdir()
    binaries = args.binary_directory.resolve()
    original, patched = binaries / "7za.exe", binaries / PATCHED_NAME
    require(sha256(original) == ORIGINAL_SHA and sha256(patched) == PATCHED_SHA and
            patch_binary(original) == patched.read_bytes(), "EXE hash or patch bytes do not match.")
    with tempfile.TemporaryDirectory(prefix="topic06-tests-", dir=Path.cwd()) as work:
        lab = Path(work)
        fixtures = build_fixtures(lab, args.fixture)
        direct = verify_direct(lab, direct_logs, original, patched, fixtures["text-logs"])
        write_json(evidence / "direct-results.json", direct)
        cli = verify_cli(lab, cli_logs, original, fixtures, args.powershell, binaries)
        write_json(evidence / "cli-results.json", cli)
    require(all(row["verified"] for row in [*direct.values(), *cli.values()]), "A verification case failed.")
    print(f"Verified {len(direct)} direct EXE cases and {len(cli)} PowerShell CLI cases.")


if __name__ == "__main__":
    main()
