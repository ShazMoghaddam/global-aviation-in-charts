from aviation.http import cache_key


def test_cache_key_keeps_host_and_path():
    assert cache_key("https://api.worldbank.org/v2/country") == "api.worldbank.org/v2/country"


def test_cache_key_hashes_query_strings():
    a = cache_key("https://example.org/data?x=1")
    b = cache_key("https://example.org/data?x=2")
    assert a.startswith("example.org/data__") and a != b
