from pathlib import Path
import random

from dataset.generate_dataset import SEED, expand_customers, expand_merchants, expand_triggers, load_seeds


def test_dataset_expansion_counts():
    categories, merchants_seed, customers_seed, triggers_seed = load_seeds(Path("dataset"))
    rnd = random.Random(SEED)

    merchants = expand_merchants(merchants_seed, rnd)
    customers = expand_customers(customers_seed, merchants, rnd)
    triggers = expand_triggers(triggers_seed, merchants, customers, rnd)

    assert len(categories) == 5
    assert len(merchants_seed) == 10
    assert len(customers_seed) == 15
    assert len(triggers_seed) == 25
    assert len(merchants) == 50
    assert len(customers) == 200
    assert len(triggers) == 100

