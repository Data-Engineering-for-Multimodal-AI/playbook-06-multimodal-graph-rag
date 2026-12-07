"""Regression tests for cache keys used by incident searches."""

import time

from src.edge_cache import EdgeAwareCache
from src.retrieval_system import RetrievalSystem


def test_different_top_k_searches_do_not_share_cached_results():
    cache = EdgeAwareCache.__new__(EdgeAwareCache)
    entries = {}
    cache.get_from_cache = entries.get
    cache.store_in_cache = lambda results, key: entries.__setitem__(key, (results, time.time()))

    class Retriever:
        calls = []

        def retrieve(self, **kwargs):
            self.calls.append(kwargs['top_k'])
            return [{'incident_id': str(i)} for i in range(kwargs['top_k'])]

    system = RetrievalSystem.__new__(RetrievalSystem)
    system.cache = cache
    system.retriever = Retriever()

    three = system.retrieve('Tower packet loss', top_k=3, zone_filter='Zone 11')
    five = system.retrieve('Tower packet loss', top_k=5, zone_filter='Zone 11')
    repeated = system.retrieve('Tower packet loss', top_k=3, zone_filter='Zone 11')

    assert len(three['results']) == 3 and not three['performance']['cache_hit']
    assert len(five['results']) == 5 and not five['performance']['cache_hit']
    assert len(repeated['results']) == 3 and repeated['performance']['cache_hit']
    assert system.retriever.calls == [3, 5]
    assert len(entries) == 2 and all(key.startswith('query:') for key in entries)
