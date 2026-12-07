"""Benchmark the 3 hash functions x 2 capacity strategies x 3 key sets.

Run: python benchmark.py --n 10000 --output hash_map_results.csv
"""
from __future__ import annotations
import argparse, csv, random, statistics, time
from pathlib import Path
try:
    from hash_table.associative_array import HashMap, division_hash, multiplicative_hash, fnv1a_hash
except ModuleNotFoundError:
    from associative_array import HashMap, division_hash, multiplicative_hash, fnv1a_hash

HASH_FUNCTIONS = {"division": division_hash, "multiplicative": multiplicative_hash, "fnv1a": fnv1a_hash}
CAPACITY_STRATEGIES = ("prime", "power_of_two")

FALLBACK_WORDS = """ability able about above accept account action activity actually add address after again age agency agent agree air all allow almost alone along already also although always among amount analysis animal answer any appear apply area argue around arrive art article artist ask assume at attack attention author available away back bad ball bank base be beautiful because become before begin behavior behind believe benefit best better between beyond big bird black blue board body book both boy break bring build business buy call camera can capital car care carry case catch cause cell center century certain chair challenge chance change character check child choice choose city civil claim class clear close coach cold collection college color come common community company compare computer concern condition conference consider consumer contain continue control cost could country couple course court cover create crime cultural culture current customer cut data day dead deal death debate decade decide decision deep defense degree Democrat democratic describe design despite detail develop development die difference different difficult dinner direction director discover discuss discussion disease doctor dog door down draw dream drive drop drug during each early east easy eat economic economy education effect effort eight either election else employee end energy enjoy enough enter entire environment especially establish even evening event ever every everybody everyone evidence exactly example executive exist expect experience expert explain eye face fact factor fail fall family far fast father fear federal feel feeling few field fight figure film final finally financial find fine finish fire firm first fish five floor fly focus follow food foot force foreign forget form former forward four free friend from front full fund future game garden gas general generation get girl give glass go goal good government great green ground group grow growth guess hair half hand hang happen happy hard have head health hear heart heat heavy help here high history hit hold home hope hospital hot hotel hour house how however human hundred husband idea identify image imagine impact important improve include increase indeed indicate individual industry information inside instead institution interest interesting international interview into investment involve issue item job join just keep key kid kind kitchen know knowledge land language large last late laugh law lawyer lead leader learn least leave left legal less let letter level life light like likely line list listen little live local long look lose loss love low machine magazine main maintain major make man manage management many market marriage material matter may maybe mean measure media medical meet meeting member memory mention message method middle might military million mind minute mission model modern moment money month more morning most mother mouth move movement movie much music must name nation national natural nature near nearly necessary need network never new news next nice night no none north not note notice now number occur offer office officer official often old once one only open operation opportunity option order organization other others out outside over own owner page pain paper parent part particular partner party pass past patient pattern pay peace people perform performance perhaps period person personal phone physical pick picture piece place plan plant play player point police policy political politics poor popular position possible power practice prepare present president pressure prevent price private probably problem process produce product production professional professor program project property protect prove provide public pull purpose push put quality question quick quickly quite race radio raise range rate rather reach read ready real reality realize reason receive recent recognize record red reduce reflect region relate relationship religious remain remember remove report represent Republican require research resource respond response responsibility rest result return reveal rich right rise risk road rock role room rule run safe same save say scene school science scientist score sea season seat second section security see seek seem sell send senior sense series serious serve service set seven several shake share she shoot short should show side sign significant similar simple simply since sing single sister sit site situation six size skill skin small smile social society some somebody someone something sometimes son song soon sort sound source south space speak special specific speech spend sport spring staff stage stand standard star start state statement station stay step still stock stop story strategy street strong structure student study stuff style subject success successful such suddenly suffer suggest summer support sure surface system table take talk task tax teach teacher team technology television tell ten tend term test than thank that the their them themselves then theory there these they thing think third this those though thought thousand threat three through throughout throw thus time today together tonight too top total tough toward town trade traditional training travel treat treatment tree trial trip trouble true truth try turn two type under understand unit until upon use usually value various very view visit voice vote wait walk wall want war watch water way we weapon wear week weight well west western what whatever when where whether which while white who whole whom whose why wide wife will win wind window wish with within without woman wonder word work worker world worry would write writer wrong yard year yes yet you young your""".split()

def word_keys(n: int) -> list[str]:
    for filename in ("/usr/share/dict/words", "/usr/share/dict/american-english", "/usr/share/dict/british-english"):
        path = Path(filename)
        if path.is_file():
            words = [line.strip() for line in path.read_text(errors="ignore").splitlines() if line.strip().isalpha()]
            if words:
                return (words + [f"{w}{i}" for i, w in enumerate(words)] * (n // len(words) + 1))[:n]
    try:
        import cmudict  # optional installed English pronunciation dictionary
        words = sorted({word.lower() for word in cmudict.words() if word.isalpha()})
        if len(words) >= n:
            return words[:n]
    except ImportError:
        pass
    # Last-resort built-in sample; for large N, suffixes keep keys unique.
    return (FALLBACK_WORDS + [f"word{i}" for i in range(max(0, n-len(FALLBACK_WORDS)))])[:n]

def make_key_sets(n: int) -> dict[str, list]:
    rng = random.Random(2026)
    return {"sequential_ints": list(range(n)),
            "random_ints": [rng.randrange(0, 2**31) for _ in range(n)],
            "english_words": word_keys(n)}

def measure(keys, hash_fn, strategy):
    table = HashMap(hash_fn=hash_fn, capacity_strategy=strategy)
    start = time.perf_counter()
    for i, key in enumerate(keys): table.set(key, i)
    insert_s = time.perf_counter() - start
    start = time.perf_counter()
    for i, key in enumerate(keys):
        if table.get(key) != i: raise AssertionError(f"lookup mismatch: {key!r}")
    lookup_s = time.perf_counter() - start
    loads = [len(bucket) for bucket in table._buckets]
    variance = statistics.pvariance(loads)
    mean_load = len(keys) / len(loads)
    return {"n": len(keys), "capacity": len(loads), "load_factor": mean_load,
            "bucket_variance": variance, "normalized_variance": variance / mean_load,
            "empty_buckets": loads.count(0),
            "max_bucket_size": max(loads, default=0), "insert_seconds": insert_s,
            "lookup_seconds": lookup_s}

def run(output: Path, n: int):
    rows = []
    for hash_name, hash_fn in HASH_FUNCTIONS.items():
        for strategy in CAPACITY_STRATEGIES:
            for key_type, keys in make_key_sets(n).items():
                metrics = measure(keys, hash_fn, strategy)
                row = {"hash_function": hash_name, "capacity_strategy": strategy,
                       "key_type": key_type, **metrics}
                rows.append(row)
                print(f"{hash_name:14} {strategy:12} {key_type:18} capacity={metrics['capacity']:6} "
                      f"variance={metrics['bucket_variance']:8.3f} insert={metrics['insert_seconds']:.4f}s "
                      f"lookup={metrics['lookup_seconds']:.4f}s")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    return rows

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10_000)
    parser.add_argument("--output", type=Path, default=Path("hash_map_results.csv"))
    args = parser.parse_args()
    run(args.output, args.n)
