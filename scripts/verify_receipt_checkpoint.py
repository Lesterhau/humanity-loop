"""Verify all five receipt lanes in a local Git store. Read-only by default; optional local checkpoint promotion."""
import argparse
import json
import os
import stat
import tempfile
from pathlib import Path
import subprocess
import sys

import cap_receipt_pilot as cap
import receipt_state_store as state

LANES = ("cap", "critical", "federal", "evidence", "sentinel")

def unique_object(items):
    out = {}
    for key, value in items:
        cap.require(key not in out, "duplicate_input_key")
        out[key] = value
    return out

def load(path):
    with Path(path).open("rb") as file:
        raw = file.read(16385)
    cap.require(len(raw) <= 16384, "input_too_large")
    return json.loads(raw, object_pairs_hook=unique_object)

def pins(values):
    cap.require(type(values) is dict and set(values) == set(LANES), "five_distinct_lanes_required")
    cap.require(all(type(sha) is str and cap.SHA.fullmatch(sha) for sha in values.values()),
                "full_commit_sha_required")
    cap.require(len(set(values.values())) == len(LANES), "reused_lane_commit")
    return values

def verify(repo, anchors, prior, candidates):
    anchors, candidates = pins(anchors), pins(candidates)
    if prior is None:
        # An explicit bootstrap is anchored to the independently reviewed seed set.
        previous = anchors
    else:
        cap.require(type(prior) is dict and set(prior) == {"version", "anchors", "heads", "counts"}
                    and type(prior["version"]) is int and prior["version"] == 1,
                    "checkpoint_schema")
        cap.require(pins(prior["anchors"]) == anchors, "checkpoint_anchor_mismatch")
        previous = pins(prior["heads"])
        previous_counts = prior["counts"]
        cap.require(type(previous_counts) is dict and set(previous_counts) == set(LANES)
                    and all(type(count) is int and count >= 1 for count in previous_counts.values()),
                    "checkpoint_counts_invalid")
    counts = {}
    for lane in LANES:
        try:
            cap.git(repo, "merge-base", "--is-ancestor", anchors[lane], previous[lane])
            cap.git(repo, "merge-base", "--is-ancestor", previous[lane], candidates[lane])
        except subprocess.CalledProcessError:
            raise cap.Hold("non_forward_or_missing_checkpoint:" + lane) from None
        history = (cap.verified_history(repo, anchors[lane], candidates[lane]) if lane == "cap"
                   else state.verified_state(repo, lane, anchors[lane], candidates[lane]))
        counts[lane] = len(history)
    return {"version": 1, "anchors": anchors, "heads": candidates, "counts": counts}

def promote(repo, anchors, candidates, checkpoint, *, initialize=False):
    """Serialize the whole read/verify/promote transaction in the reader's private directory."""
    import fcntl
    checkpoint = Path(checkpoint)
    cap.require(checkpoint.name not in ("", ".", "..") and not checkpoint.name.endswith(".lock"),
                "invalid_checkpoint_filename")
    parent = checkpoint.parent.resolve(strict=True)
    metadata = parent.stat()
    cap.require(stat.S_ISDIR(metadata.st_mode) and metadata.st_uid == os.geteuid()
                and metadata.st_mode & 0o077 == 0, "reader_directory_must_be_private")
    target = parent / checkpoint.name
    lock = parent / (checkpoint.name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+b") as handle:
        cap.require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode), "invalid_checkpoint_lock")
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            info = target.lstat()
        except FileNotFoundError:
            cap.require(initialize, "checkpoint_missing_requires_reviewed_bootstrap")
            prior = None
        else:
            cap.require(not initialize, "checkpoint_already_initialized")
            cap.require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid(),
                        "invalid_checkpoint_file")
            prior = load(target)
            cap.require(prior is not None, "checkpoint_schema")
        result = verify(repo, anchors, prior, candidates)
        if prior == result:
            return result
        fd, tmp = tempfile.mkstemp(prefix="." + target.name + ".", dir=parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as output:
                json.dump(result, output, indent=2, sort_keys=True)
                output.write("\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(tmp, target)
            dir_fd = os.open(parent, os.O_DIRECTORY | os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        finally:
            Path(tmp).unlink(missing_ok=True)
        return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("anchors", help="Independently reviewed five-lane seed SHA map")
    parser.add_argument("candidates", help="Five-lane candidate SHA map")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--checkpoint", help="Last locally retained verified checkpoint")
    group.add_argument("--bootstrap", action="store_true", help="Start from reviewed seeds")
    group.add_argument("--promote-checkpoint", type=Path, help="Verify and update a private local checkpoint under lock")
    parser.add_argument("--initialize-checkpoint", action="store_true", help="Explicit reviewed bootstrap; only with --promote-checkpoint")
    args = parser.parse_args(argv)
    if args.initialize_checkpoint and args.promote_checkpoint is None:
        parser.error("--initialize-checkpoint requires --promote-checkpoint")
    try:
        anchors, candidates = load(args.anchors), load(args.candidates)
        if args.promote_checkpoint is not None:
            result = promote(args.repo, anchors, candidates, args.promote_checkpoint,
                             initialize=args.initialize_checkpoint)
        else:
            prior = None if args.bootstrap else load(args.checkpoint)
            cap.require(args.bootstrap or prior is not None, "checkpoint_schema")
            result = verify(args.repo, anchors, prior, candidates)
    except (OSError, ValueError, ImportError, subprocess.SubprocessError) as error:
        print("HOLD: " + (str(error) if isinstance(error, cap.Hold) else type(error).__name__),
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
