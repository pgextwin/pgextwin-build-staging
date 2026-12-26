"""Render a separate private build entry point locally. No network or in-place edits."""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATH = ".github/workflows/batch-slot-final.yml"
SCRIPTS = "scripts/final-private-prep"


def render(source):
    # Change only the workflow contract and the selected envelope transport.
    # Leave all slot resolution, receipt validation and execution in the private driver.
    for old, new, count in [
        (".github/workflows/single-slot-final.yml", PATH, 2),
        ('{"expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"}',
         '{"expected_commit","width","packets"}', 1),
        ('wf["one_slot_no_matrix"] is True',
         'wf["one_slot_no_matrix"] is False and wf["wave_limit"] == 5', 1),
        ('def main():', 'def run_lane(argv, extract_lane):', 1),
        ('args=a.parse_args()', 'args=a.parse_args(argv)', 1),
        ('q1.extract_event(os.environ["GITHUB_EVENT_PATH"],input_dir,row["slot_key"])',
         'extract_lane(q1,input_dir,row["slot_key"])', 1),
        ('if __name__=="__main__":sys.exit(main())', '', 1),
    ]:
        if source.count(old) != count:
            raise ValueError("Private driver drift, review the wave adapter")
        source = source.replace(old, new)
    compile(source, "wave-build.py", "exec")
    return source.encode()


def prepare(source):
    # Use only the existing frame builder, never the single-slot pack command.
    source, sep, _ = source.partition("def pack(a):")
    if not sep:
        raise ValueError("private frame helper drift")
    for old, new, count in [
        ('w=module("single-slot-final")', 'w=module("wave-build")', 1),
        (".github/workflows/single-slot-final.yml", PATH, 3),
        ('["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"]',
         '["expected_commit","width","packets"]', 1),
        ('"one_slot_no_matrix":True', '"one_slot_no_matrix":False,"wave_slots":a.slots,"wave_limit":5', 1),
    ]:
        if source.count(old) != count:
            raise ValueError("private frame helper drift")
        source = source.replace(old, new)
    compile(source, "prepare-wave.py", "exec")
    return source.encode()


def outputs(root):
    scripts = root / SCRIPTS
    return {root / PATH: (HERE / "batch-slot-final.yml.in").read_bytes(),
            scripts / "prepare-wave.py": prepare((scripts / "prepare-seq1-dispatch.py").read_text(encoding="utf8")),
            scripts / "slot_wave.py": (HERE / "slot_wave.py").read_bytes(),
            scripts / "wave-build.py": render((scripts / "single-slot-final.py").read_text(encoding="utf8"))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    files = outputs(args.candidate)
    if any(p.exists() for p in files):
        parser.error("output exists, compare with a clean local render")
    for path, data in files.items():
        with path.open("xb") as f:
            f.write(data)
        print(path)
