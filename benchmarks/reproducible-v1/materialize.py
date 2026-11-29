"""Verify or materialize the locked reproducible-v1 benchmark corpus."""
import argparse
from hashlib import sha256, shake_256
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
FAMILIES = ("repeated", "logs", "jsonl", "binary-records", "mixed", "entropy")
SIZES = (4096, 65536, 1048576)
VARIANTS = 6


def noise(family, variant, size):
    return shake_256(f"isobar/reproducible-v1/{family}/{variant:02}".encode("ascii")).digest(size)


def fixture(family, variant, size):
    if family == "entropy":
        return noise(family, variant, size)
    if family == "repeated":
        pattern = noise(family, variant, 8) + bytes(24)
        return (pattern * (size // len(pattern) + 1))[:size]
    if family == "mixed":
        block = noise(family, variant, size // 2)
        return b"".join(bytes(512) + block[i:i + 512] for i in range(0, len(block), 512))

    payload = bytearray()
    for index in range(size):
        sensor = (index + variant) % 19
        value = (index * (variant + 3)) % 65521
        if family == "logs":
            status = "retry" if index % 23 == 0 else "ok"
            payload += f"event={index:08} origin=node-{sensor:02} lane={variant:02} status={status}\n".encode("ascii")
        elif family == "jsonl":
            payload += f'{{"id":{index},"sensor":{sensor},"series":{variant},"reading":{value}}}\n'.encode("ascii")
        else:
            payload += struct.pack("<IIHHI", index, value, variant, sensor, index // 64)
        if len(payload) >= size:
            return bytes(payload[:size])
    raise ValueError(f"Could not generate {family} fixture")


def corpus():
    for family in FAMILIES:
        for variant in range(1, VARIANTS + 1):
            for size in SIZES:
                name = f"{family}-{variant:02}-{size}.bin"
                yield name, fixture(family, variant, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", help="new output directory")
    args = parser.parse_args()
    lock = json.loads((ROOT / "corpus.lock").read_bytes())
    plan = json.loads((ROOT / "plan.json").read_bytes())
    fixtures = list(corpus())
    actual = [{"file": name, "bytes": len(data), "sha256": sha256(data).hexdigest()}
              for name, data in fixtures]
    corpus_plan = {
        "families": list(FAMILIES),
        "variants_per_family": VARIANTS,
        "sizes_bytes": list(SIZES),
    }
    if (
        lock["format"] != "isobar-corpus-lock-v1"
        or lock["suite"] != plan["suite"]
        or plan["corpus"] != corpus_plan
        or lock["fixtures"] != actual
        or len({row["sha256"] for row in actual}) != len(actual)
    ):
        parser.exit(1, "Corpus generator, plan and lock disagree\n")
    if args.output is not None:
        args.output.mkdir()
        for name, data in fixtures:
            (args.output / name).write_bytes(data)
    print(f"Verified {len(fixtures)} fixtures ({sum(row['bytes'] for row in actual):,} bytes)")


if __name__ == "__main__":
    main()
