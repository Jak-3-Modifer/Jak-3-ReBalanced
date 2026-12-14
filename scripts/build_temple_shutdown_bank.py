"""Add the native ELEC_GATE_OFF cue to Temple B, using locally extracted assets.

Run from any directory before compiling GOAL. No game assets are redistributed.
Original Temple sounds, grains, sample offsets, names and userdata are retained.
"""

from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
CUE = b"ELEC_GATE_OFF"


def u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def bank(path):
    raw = path.read_bytes()
    kind, chunks = struct.unpack_from("<II", raw)
    assert chunks == 2, "Expected a two-chunk SFX bank"
    regions = [struct.unpack_from("<II", raw, 8 + 8 * i) for i in range(2)]
    data, samples = [raw[start:start + size] for start, size in regions]
    assert data[:4] == b"SBlk" and u32(data, 4) == 3
    assert u32(data, 8) & 0x300 == 0x300, "Names and userdata required"
    return kind, bytearray(data), bytearray(samples)


def name_buckets(data):
    base = u32(data, 56)
    table = base + u32(data, base + 8)
    result = []
    for index in struct.unpack_from("<32h", data, base + 24):
        entries = []
        offset = table + index * 20
        while data[offset:offset + 4] != bytes(4):
            entries.append(bytes(data[offset:offset + 20]))
            offset += 20
        result.append(entries)
    return result


def append_aligned(data, payload):
    data.extend(bytes((-len(data)) % 16))
    offset = len(data)
    data.extend(payload)
    return offset


def sounds(data):
    count = struct.unpack_from("<h", data, 22)[0]
    first = u32(data, 28)
    return [bytes(data[first + i * 12:first + (i + 1) * 12]) for i in range(count)]


def grains(data, sound):
    count = struct.unpack_from("<b", sound, 4)[0]
    start = u32(data, 32) + u32(sound, 8)
    return [bytes(data[start + i * 8:start + (i + 1) * 8]) for i in range(count)]


def build():
    kind, original, old_samples = bank(ROOT / "iso_data/jak3/SBK/TEMPLE3.SBK")
    _, source, source_samples = bank(ROOT / "iso_data/jak3/SBK/SEWER3.SBK")
    source_names = {entry[:16].rstrip(b"\0"): struct.unpack_from("<h", entry, 16)[0]
                    for bucket in name_buckets(source) for entry in bucket}
    index = source_names[CUE]
    cue = bytearray(sounds(source)[index])
    data, samples = bytearray(original), bytearray(old_samples)
    old_sounds = sounds(original)
    old_grain_count = struct.unpack_from("<h", original, 24)[0]
    grain_table = bytearray(original[u32(original, 32):u32(original, 32) + old_grain_count * 8])
    copied_samples = {}
    for raw_grain in grains(source, cue):
        opcode, delay = struct.unpack("<Ii", raw_grain)
        grain_type, value = opcode >> 24, opcode & 0xFFFFFF
        if grain_type in (1, 9, 4):
            size = 16 if grain_type == 4 else 24
            start = u32(source, 52) + value
            payload = bytearray(source[start:start + size])
            if grain_type in (1, 9):
                sample = u32(payload, 16)
                if sample not in copied_samples:
                    end = sample
                    while True:
                        assert end + 16 <= len(source_samples), "Unterminated ADPCM sample"
                        end += 16
                        if source_samples[end - 15] & 1:
                            break
                    copied_samples[sample] = append_aligned(samples, source_samples[sample:end])
                struct.pack_into("<I", payload, 16, copied_samples[sample])
            value = append_aligned(data, payload) - u32(original, 52)
            assert 0 <= value < 1 << 24
            opcode = grain_type << 24 | value
        else:
            # This particular cue has no child sounds or other pointer-bearing grains.
            assert grain_type in (21, 22, 30, 33, 34, 41), grain_type
        grain_table.extend(struct.pack("<Ii", opcode, delay))
    struct.pack_into("<I", cue, 8, old_grain_count * 8)
    struct.pack_into("<I", data, 28, append_aligned(data, b"".join(old_sounds) + cue))
    struct.pack_into("<I", data, 32, append_aligned(data, grain_table))

    buckets = name_buckets(original)
    assert not any(entry[:16].rstrip(b"\0") == CUE for bucket in buckets for entry in bucket)
    # Preserve existing hash chains; the PC loader registers names from every chain.
    buckets[0].insert(0, struct.pack("<16shh", CUE, len(old_sounds), 0))
    names_start, userdata_start = u32(original, 56), u32(original, 60)
    assert userdata_start > names_start
    names = bytearray(original[names_start:userdata_start])
    table = bytearray()
    for bucket, entries in enumerate(buckets):
        struct.pack_into("<h", names, 24 + bucket * 2, len(table) // 20)
        table.extend(b"".join(entries) + bytes(20))
    struct.pack_into("<I", names, 8, len(names))
    names.extend(table)
    struct.pack_into("<I", data, 56, append_aligned(data, names))
    userdata = original[userdata_start:userdata_start + len(old_sounds) * 16]
    source_userdata = u32(source, 60) + index * 16
    userdata.extend(source[source_userdata:source_userdata + 16])
    struct.pack_into("<I", data, 60, append_aligned(data, userdata))
    struct.pack_into("<3h", data, 22, len(old_sounds) + 1,
                     len(grain_table) // 8,
                     struct.unpack_from("<h", original, 26)[0] + len(copied_samples))
    struct.pack_into("<II", data, 40, len(samples), max(u32(original, 44), len(samples)))

    # Check all original sound records, grain records, samples, names and userdata.
    assert sounds(data)[:-1] == old_sounds
    assert samples[:len(old_samples)] == old_samples
    for old_sound, new_sound in zip(old_sounds, sounds(data)):
        assert grains(original, old_sound) == grains(data, new_sound)
    assert u32(data, 52) == u32(original, 52)
    assert data[u32(data, 60):u32(data, 60) + len(old_sounds) * 16] == userdata[:-16]
    new_entries = {entry for bucket in name_buckets(data) for entry in bucket}
    assert all(entry in new_entries for bucket in name_buckets(original) for entry in bucket)
    sample_offset = (24 + len(data) + 15) & ~15
    output = struct.pack("<6I", kind, 2, 24, len(data), sample_offset, len(samples))
    output += data + bytes(sample_offset - 24 - len(data)) + samples
    destination = ROOT / "custom_assets/jak3/soundbanks/TEMPLE3.SBK"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output)
    destination.with_name("temple3-local.gp").write_text(
        '(defstep :in "custom_assets/jak3/soundbanks/TEMPLE3.SBK"\n'
        '  :tool \'copy\n'
        '  :out \'("$OUT/iso/TEMPLE3.SBK"))\n'
        encoding="ascii",
    )
    print(f"Built {destination}: preserved {len(old_sounds)} sounds; added {CUE.decode()} "
          f"with {len(grains(source, cue))} grains and {len(copied_samples)} samples.")


if __name__ == "__main__":
    build()
