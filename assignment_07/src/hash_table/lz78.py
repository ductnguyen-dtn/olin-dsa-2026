"""LZ78 compression: encoder (required) and decoder (extra credit).

The codebook itself is built on top of this assignment's `HashMap`: each
node of the codebook trie is a `HashMap[int, int]` mapping the next input
byte to the child node's code, so the codebook lookup that drives the whole
algorithm is going through the hash table from `associative_array.py`
rather than a Python dict.

Encoding walks the input one byte at a time, following child links as long
as the current (node, byte) pair already has a child. The moment it hits a
byte with no child, it emits (current node's code, that byte), adds the new
child, and restarts from the root. Decoding reverses this: it rebuilds the
same table of code -> byte-string in lockstep, so code `c` always means
"whatever `table[c]` meant when it was assigned."

`compress`/`decompress` go one step further than the codebook and actually
pack the emissions into a real bitstream (`pack_emissions`/
`unpack_emissions`), since the assignment asks for full credit to require
an actual encoded string rather than just the codebook structure. Each
code is written using only as many bits as the codebook could possibly
need at that point in the stream, the same variable-width idea as the
`BinaryWriter`/`BinaryReader` classes from the LZ78 day in class.
"""

from __future__ import annotations

from dataclasses import dataclass

from hash_table.associative_array import HashMap

Emission = tuple[int, int | None]
"""(code, byte): `byte` is the literal byte that broke the match, or `None`
for the one emission (at most) that flushes a final, already-known prefix
at the end of the input with nothing new to add to the codebook."""


def lz78_encode(data: bytes) -> list[Emission]:
    """The codebook, as a trie: node 0 is the root (the empty string).
    `children[node]` is a HashMap from "next byte" to "child node"."""
    children: list[HashMap[int, int]] = [HashMap()]
    emissions: list[Emission] = []

    current_node = 0
    for byte in data:
        child_map = children[current_node]
        if child_map.contains(byte):
            current_node = child_map.get(byte)
            continue
        emissions.append((current_node, byte))
        child_map.set(byte, len(children))
        children.append(HashMap())
        current_node = 0

    if current_node != 0:
        emissions.append((current_node, None))

    return emissions


def lz78_decode(emissions: list[Emission]) -> bytes:
    table: list[bytes] = [b""]
    output: list[bytes] = []
    for code, byte in emissions:
        if byte is None:
            output.append(table[code])
        else:
            entry = table[code] + bytes([byte])
            output.append(entry)
            table.append(entry)
    return b"".join(output)


def compress_text(text: str) -> bytes:
    return compress(text.encode("utf-8"))


def decompress_text(blob: bytes) -> str:
    return decompress(blob).decode("utf-8")


def compress(data: bytes) -> bytes:
    return pack_emissions(lz78_encode(data))


def decompress(blob: bytes) -> bytes:
    return lz78_decode(unpack_emissions(blob))


def _bits_needed(table_size: int) -> int:
    """How many bits it takes to represent any value in [0, table_size)."""
    return max(1, (table_size - 1).bit_length())


@dataclass
class _BitWriter:
    _bytes: bytearray
    _bit_buffer: int = 0
    _bits_in_buffer: int = 0

    def write_bits(self, value: int, num_bits: int) -> None:
        self._bit_buffer = (self._bit_buffer << num_bits) | value
        self._bits_in_buffer += num_bits
        while self._bits_in_buffer >= 8:
            self._bits_in_buffer -= 8
            byte = (self._bit_buffer >> self._bits_in_buffer) & 0xFF
            self._bytes.append(byte)
        self._bit_buffer &= (1 << self._bits_in_buffer) - 1

    def flush(self) -> bytes:
        if self._bits_in_buffer > 0:
            pad = 8 - self._bits_in_buffer
            self._bytes.append((self._bit_buffer << pad) & 0xFF)
            self._bit_buffer = 0
            self._bits_in_buffer = 0
        return bytes(self._bytes)


@dataclass
class _BitReader:
    _data: bytes
    _byte_pos: int = 0
    _bit_buffer: int = 0
    _bits_in_buffer: int = 0

    def read_bits(self, num_bits: int) -> int:
        while self._bits_in_buffer < num_bits:
            self._bit_buffer = (self._bit_buffer << 8) | self._data[self._byte_pos]
            self._byte_pos += 1
            self._bits_in_buffer += 8
        self._bits_in_buffer -= num_bits
        value = (self._bit_buffer >> self._bits_in_buffer) & ((1 << num_bits) - 1)
        self._bit_buffer &= (1 << self._bits_in_buffer) - 1
        return value


_COUNT_HEADER_BITS = 32
_BYTE_BITS = 8


def pack_emissions(emissions: list[Emission]) -> bytes:
    writer = _BitWriter(bytearray())
    writer.write_bits(len(emissions), _COUNT_HEADER_BITS)

    table_size = 1  # mirrors lz78_decode's `table`, which starts as [b""]
    for code, byte in emissions:
        writer.write_bits(code, _bits_needed(table_size))
        if byte is None:
            writer.write_bits(0, 1)
        else:
            writer.write_bits(1, 1)
            writer.write_bits(byte, _BYTE_BITS)
            table_size += 1

    return writer.flush()


def unpack_emissions(blob: bytes) -> list[Emission]:
    reader = _BitReader(blob)
    count = reader.read_bits(_COUNT_HEADER_BITS)

    emissions: list[Emission] = []
    table_size = 1
    for _ in range(count):
        code = reader.read_bits(_bits_needed(table_size))
        has_byte = reader.read_bits(1)
        if has_byte:
            byte = reader.read_bits(_BYTE_BITS)
            emissions.append((code, byte))
            table_size += 1
        else:
            emissions.append((code, None))

    return emissions
