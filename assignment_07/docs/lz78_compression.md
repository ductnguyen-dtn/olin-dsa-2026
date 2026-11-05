# LZ78 Compression on a Hash-Table-Backed Codebook

## What this covers

This assignment asked for an associative array backed by a hash table, then
an application built on top of it. I picked LZ78 compression. This writeup
covers how the hash table is built, how the codebook and compression pack
into that hash table, and what the compression ratio actually looks like
across several real inputs with very different amounts of redundancy.

## The hash table

`src/hash_table/associative_array.py` implements `HashMap[K, V]` with
separate chaining: every bucket is a plain list of `(key, value)` pairs,
and a key lands in `hash(key) % capacity`, the division method the
assignment asks for. Bucket counts come from a hardcoded list of primes
that roughly double each time (7, 17, 37, 79, 163, ...), rather than
powers of two. Powers of two are the more common choice in production hash
tables because the modulo becomes a bitmask, but they interact badly with
the division method specifically: if a set of keys all share a factor with
the table size, which happens easily when the size is a power of two and
the keys are themselves even or otherwise structured, every one of those
keys lands in the same handful of buckets no matter how good the hash
function is. A prime table size does not have that problem, since it
shares no nontrivial factor with anything.

The table grows once the load factor would cross 0.75 on the next insert.
Growing means picking the next prime in the list and rehashing every
existing entry into the new, larger bucket array, since every key's bucket
depends on the capacity. `test_rehash_preserves_all_entries_across_several_growths`
pushes 2000 keys through the table, which forces it through several of
those prime sizes, and checks that every single key is still retrievable
afterward and that the capacity actually grew.

## LZ78 encoding, as a trie of hash tables

The classic description of LZ78 is: keep a codebook that starts with just
the empty string mapped to code 0, scan the input for the longest prefix
already in the codebook, and when you hit a character that breaks the
match, emit the code for what you did match plus that new character, and
add the extended string to the codebook as a new code.

Implemented directly on strings, that scan is slow, because checking
whether `current + next_char` is in the codebook means re-hashing a
growing string on every single byte. Instead, `lz78.py` represents the
codebook as a trie: each node is one `HashMap[int, int]` that maps "next
byte" to "child node's code." Walking the input byte by byte just means
following child links one hop at a time, which is where this assignment's
own hash table actually gets used for something, instead of just existing
as a self-contained data structure with its own test file. The moment a
byte has no child from the current node, that is the new codeword: emit
`(current node, that byte)`, add the child, and restart from the root.

Decoding reverses this without needing a trie at all: it just rebuilds a
flat list where `table[code]` is whatever byte-string that code meant when
it was assigned, in the same order the encoder assigned them, so a decoder
reading codes in order never needs to look anything up out of sequence.

`test_hand_verified_encode_aaaa` works through encoding `"aaaa"` by hand
in the docstring and checks the implementation against it byte for byte.
`test_encode_decode_roundtrip` then checks the round trip (encode followed
by decode returns the original bytes) on inputs ranging from the empty
string to every byte value repeated several times over.

## Making the encoded output an actual bitstream

The codebook and the list of `(code, byte)` emissions it produces are not
by themselves a compressed file. For full credit the assignment wants an
actual encoded string, so `pack_emissions` and `unpack_emissions` turn that
emission list into a real sequence of bits and back.

The size of each code is not fixed. Early in the stream, when the codebook
only has a handful of entries, a code only needs one or two bits; later,
once the codebook has thousands of entries, a code needs more. Both the
writer and the reader track the codebook's size as they go and compute the
same bit width at the same point in the stream, so the width itself never
has to be stored. Each emission also carries one flag bit for whether a
literal byte follows it, since the very last emission in a stream can be a
"flush" with no new byte attached, and then (when the flag says a byte
follows) eight more bits for that byte. A four-byte count at the very
start of the stream tells the reader how many emissions to expect, so it
knows when to stop instead of guessing from the padding at the end of the
last byte. `test_compress_decompress_roundtrip_through_real_bitstream`
round-trips several inputs through this actual bitstream, not just the
in-memory emission list, and `test_compress_actually_shrinks_highly_repetitive_input`
checks that the packed output is smaller than the input for a case where
it obviously should be.

## Decoder (extra credit)

`lz78_decode` and `unpack_emissions`, together exposed as `decompress`, are
the full decoder: unpack the bitstream back into emissions, then rebuild
the original bytes from those emissions the same way `lz78_decode` always
has. Every roundtrip test in `tests/test_lz78.py` exercises this path, not
just the encoder.

## Real compression results

`src/hash_table/benchmark.py` runs the compressor on seven inputs chosen to
span the range from best case to worst case, and writes the results to
`benchmark_data/compression_results.csv`. The real numbers from running it:

| input | original bytes | compressed bytes | ratio |
|---|---|---|---|
| Alice in Wonderland (real English prose) | 153,480 | 83,124 | 0.542 |
| Alice in Wonderland, first 10 KB | 10,000 | 6,758 | 0.676 |
| `"ab" * 20000` | 40,000 | 838 | 0.021 |
| `"x" * 20000` | 20,000 | 397 | 0.020 |
| random text, 4-letter alphabet | 20,000 | 8,766 | 0.438 |
| random text, 26-letter alphabet | 20,000 | 17,149 | 0.857 |
| uniformly random bytes, full 256-byte alphabet | 20,000 | 26,097 | 1.305 |

Lower ratio is better (smaller output relative to input). The two
synthetic repetition cases compress to about 2% of their original size,
which makes sense since LZ78's codebook only has to learn one or two
distinct substrings before every subsequent byte is covered by an
already-known entry; past that point the whole rest of the input is
basically free. Real English prose lands in the middle at 0.542, better
than either random-text case but nowhere near the repetition cases,
because English has plenty of recurring words and letter combinations but
nothing like the extreme periodicity of `"ab" * 20000`.

The random-alphabet cases are the most informative part of this table.
Shrinking the alphabet from 26 letters down to 4 improves the ratio from
0.857 to 0.438 with nothing else changed, because a 4-letter alphabet
forces the same short substrings to recur purely by chance, which is
exactly what LZ78's codebook can exploit, even with no real structure
behind it. Pushed to the extreme, with a full 256-value byte alphabet and
genuinely uniform randomness, the compressed output is actually larger
than the input: a ratio of 1.305. That is not a bug, it is the expected
result for an incompressible input. Every byte is close to equally likely
to be new, so the codebook keeps emitting new codewords and literal bytes
almost every step with almost no reuse, and the bookkeeping overhead
(the growing code widths and the one flag bit per emission) adds more
bits than it manages to save. It is a reminder that LZ78, like any
lossless compressor, cannot shrink every possible input: by a counting
argument there is no lossless scheme that shrinks all inputs of a given
length, since there are not enough shorter bit strings to give each input
its own unique shorter encoding.

## Where this sits relative to the hash table

Both halves of this assignment end up load-bearing for each other. The
hash table's correctness tests do not depend on LZ78 at all, but LZ78's
own correctness does depend on the hash table working, since every single
step of encoding is a lookup or insert into one of its `HashMap` nodes.
Running the benchmark on real text, rather than only on tests fixtures, is
also what surfaced the one actual bug in this assignment: an earlier draft
of the random-bytes input accidentally re-seeded a fresh random generator
on every byte instead of once for the whole input, which silently turned
"20,000 random bytes" into "the same byte repeated 20,000 times" and made
it compress just as well as the single-character-run case. The fix was to
build the random generator once outside the loop, and the corrected
version is what produced the 1.305 ratio above, which is the result that
actually belongs in a writeup about compression limits.
