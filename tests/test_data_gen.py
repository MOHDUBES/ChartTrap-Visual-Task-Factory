from __future__ import annotations

import random

from charttrap.config import load_config
from charttrap.data_gen import generate_dataset, sample_knobs
from charttrap.schemas import ChartType


def test_deterministic_data_generation() -> None:
    cfg = load_config()
    for ct in ChartType:
        k1 = sample_knobs(random.Random(123), ct, cfg)
        k2 = sample_knobs(random.Random(123), ct, cfg)
        assert k1 == k2

        ds1 = generate_dataset("id_1", 123, ct, k1)
        ds2 = generate_dataset("id_1", 123, ct, k2)
        assert ds1 == ds2
        assert len(ds1.series) >= 1
        assert len(ds1.categories) >= 4


def test_chart_type_structural_invariants() -> None:
    cfg = load_config()
    rng = random.Random(7)

    # Dual axis always has 2 series on left and right axes
    k_dual = sample_knobs(rng, ChartType.DUAL_AXIS, cfg)
    assert k_dual.dual_axis is True
    ds_dual = generate_dataset("dual_1", 7, ChartType.DUAL_AXIS, k_dual)
    assert len(ds_dual.series) == 2
    assert ds_dual.series[0].axis == "left"
    assert ds_dual.series[1].axis == "right"

    # Pie/donut values sum to ~100%
    k_pie = sample_knobs(rng, ChartType.PIE_DONUT, cfg)
    ds_pie = generate_dataset("pie_1", 7, ChartType.PIE_DONUT, k_pie)
    assert len(ds_pie.series) == 1
    assert abs(sum(ds_pie.series[0].values) - 100.0) <= 0.2

    # Scatter has matching x_values and y values
    k_sc = sample_knobs(rng, ChartType.SCATTER, cfg)
    ds_sc = generate_dataset("sc_1", 7, ChartType.SCATTER, k_sc)
    for s in ds_sc.series:
        assert s.x_values is not None
        assert len(s.x_values) == len(s.values)
