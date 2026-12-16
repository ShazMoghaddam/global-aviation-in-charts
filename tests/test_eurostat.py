from aviation.eurostat import jsonstat_to_frame

# Two countries by two years, one value missing (sparse dict form, as Eurostat sends it).
PAYLOAD = {
    "id": ["freq", "geo", "time"],
    "size": [1, 2, 2],
    "dimension": {
        "freq": {"category": {"index": {"A": 0}}},
        "geo": {
            "category": {"index": {"BE": 0, "DE": 1}, "label": {"BE": "Belgium", "DE": "Germany"}}
        },
        "time": {"category": {"index": {"1993": 0, "1994": 1}}},
    },
    "value": {"0": 10, "1": 11, "3": 21},
}


def test_jsonstat_flattens_in_the_right_order():
    df = jsonstat_to_frame(PAYLOAD)
    got = {(r.geo, r.time): r.value for r in df.itertuples()}
    assert got == {("BE", "1993"): 10.0, ("BE", "1994"): 11.0, ("DE", "1994"): 21.0}


def test_jsonstat_adds_labels_for_varying_dimensions():
    df = jsonstat_to_frame(PAYLOAD)
    assert set(df["geo_label"]) == {"Belgium", "Germany"}


def test_jsonstat_list_values():
    payload = dict(PAYLOAD, value=[10, 11, None, 21])
    assert len(jsonstat_to_frame(payload)) == 3
