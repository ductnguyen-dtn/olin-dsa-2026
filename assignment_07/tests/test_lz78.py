import pytest

from hash_table.lz78 import (
    compress,
    compress_text,
    decompress,
    decompress_text,
    lz78_decode,
    lz78_encode,
)


def test_hand_verified_encode_aaaa() -> None:
    """Worked by hand: encoding "aaaa" byte by byte against an
    initially-empty codebook (root = code 0, meaning the empty string).

      byte 'a': no child of root for 'a' yet -> emit (0, 'a'), add a child,
                 restart at root.
      byte 'a': root now has a child for 'a' (call it node 1) -> follow it.
      byte 'a': node 1 has no child for 'a' yet -> emit (1, 'a'), add a
                 child, restart at root.
      byte 'a': root -> node 1 again, but the input ends here, mid-match ->
                 flush (1, None).
    """
    emissions = lz78_encode(b"aaaa")
    assert emissions == [(0, ord("a")), (1, ord("a")), (1, None)]


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"a",
        b"aaaa",
        b"abababab",
        b"abcabcabcabc",
        b"the quick brown fox jumps over the lazy dog, the quick brown fox",
        bytes(range(256)) * 4,
    ],
)
def test_encode_decode_roundtrip(data: bytes) -> None:
    assert lz78_decode(lz78_encode(data)) == data


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"a",
        b"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        b"abababababababababababababababababababababababababababab",
        "the quick brown fox jumps over the lazy dog".encode("utf-8") * 10,
        bytes(range(256)) * 4,
    ],
)
def test_compress_decompress_roundtrip_through_real_bitstream(data: bytes) -> None:
    """Round-trips through the actual packed bitstream (compress/decompress),
    not just the in-memory emission list, since that bitstream is what the
    assignment requires for full credit."""
    assert decompress(compress(data)) == data


def test_compress_actually_shrinks_highly_repetitive_input() -> None:
    data = b"ab" * 5000
    compressed = compress(data)
    assert len(compressed) < len(data)


def test_text_roundtrip() -> None:
    text = "mississippi river, mississippi river, mississippi river"
    assert decompress_text(compress_text(text)) == text


def test_text_roundtrip_with_non_ascii() -> None:
    text = "café au lait, café au lait — said the ’chef’"
    assert decompress_text(compress_text(text)) == text
