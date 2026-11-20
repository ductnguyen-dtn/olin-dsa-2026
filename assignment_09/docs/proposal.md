# Project Plan: Hash Table Performance (Hash Functions and Bin-Count Strategy)

[Assignment page](https://olindsa2026.github.io/assignments/assignment_09.html)

## Project description

For my final project I'm extending the hash table from Assignment 7. That assignment listed two extra credit ideas I didn't do: try a different hash function, and compare prime bin counts to power of two bin counts. I'm doing both of those now, with real tests.

I'm adding a way to swap out the hash function in my `HashMap`. Right now it only uses the division method. I'll add at least two more hash functions: a multiplicative hash and a byte based hash like FNV-1a. Then I'll run every combination of hash function and bin count style against a few kinds of keys. Things like sequential numbers, random numbers, and English words. I'll measure how evenly keys spread across buckets and how fast lookups and inserts are. I want to see if primes really do beat powers of two once the hash function is actually good, or if that only matters when the hash function is weak.

## Team

Working solo.

## Learning goals

I want to understand how the hash function and the table size work together, not as two separate choices. I want real numbers instead of just trusting the "use primes" advice from the textbook.

## Deliverables

1. Extended `HashMap` with a swappable hash function, plus at least two real alternatives.
   - A: three or more hash functions, each one tested for correctness, compared across at least three key types and both bin count styles.
   - B: two hash functions compared across both bin count styles, with correctness tests.
   - C: one extra hash function that works, with no real comparison.

2. A benchmark script with real collision and timing data.
   - A: a full sweep across every hash function, both bin count styles, and all key types, with a plot.
   - B: a partial sweep shown as a table.
   - C: a few manual timing numbers, no real sweep.

3. A writeup on the results.
   - A: explains why each result happens, connects it back to how the division method and clustering actually work, and points out any case where bin count style didn't matter.
   - B: reports the numbers with some basic explanation.
   - C: reports the numbers with no explanation.

## Schedule

By 11/19 (non-stretch): hash function is swappable in `HashMap`. At least two alternative hash functions work and pass correctness tests. Same keys come back no matter which hash function is active.

Stretch for 11/19: a first version of the benchmark script running on one key type.

By 12/7 (non-stretch): full benchmark sweep done across all hash functions, both bin count styles, and at least three key types. Writeup done with real data and explanation. Slides ready.

Stretch for 12/7: a fourth hash function or a fourth key type added to the sweep.
