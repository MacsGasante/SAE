# Analyze three draws in memory

After following the [development setup](../../README.md#development), run this
example with Python. It uses three fictional draws, in chronological order.
All three engines analyze the same dataset.

```python
from sae.analytics.delay import DelayEngine
from sae.analytics.frequency import FrequencyEngine
from sae.analytics.probability import ProbabilityEngine
from sae.kernel.collections import Combination
from sae.kernel.dataset import Dataset
from sae.kernel.domain import Draw, DrawDate, DrawId
from sae.kernel.foundation import Number


def draw(index: int, day: int, *values: int) -> Draw:
    return Draw(
        id=DrawId(index),
        date=DrawDate.from_ymd(2026, 1, day),
        combination=Combination(*(Number(value) for value in values)),
    )


dataset = Dataset(
    [
        draw(1, 7, 1, 2, 3, 4, 5, 6),
        draw(2, 10, 1, 7, 8, 9, 10, 11),
        draw(3, 15, 2, 3, 4, 5, 6, 7),
    ]
)

frequency = FrequencyEngine.analyze(dataset)
delay = DelayEngine.analyze(dataset)
probability = ProbabilityEngine.analyze(dataset)

print("draws:", frequency.draw_count)
print("number frequency delay probability")
for value in (1, 2, 8, 90):
    number = Number(value)
    print(
        value,
        frequency.frequency(number),
        delay.delay(number),
        f"{probability.probability(number):.3f}",
    )
```

Expected output (rates rounded to three decimal places):

```text
draws: 3
number frequency delay probability
1 2 1 0.667
2 2 0 0.667
8 1 1 0.333
90 0 None 0.000
```

- **Frequency** counts draws containing a number. Both 1 and 2 appear twice.
- **Delay** counts draws since the last occurrence, not calendar days. The
  last draw contains 2, so its delay is 0. The preceding draw contains 1,
  so its delay is 1, even though the dates are five days apart. For 90 the
  delay is `None`: there is no occurrence in this dataset to count from.
- **Probability** here is an empirical rate: divide the frequency by the
  three draws, not the 18 individual values. For example, 8 appears in
  one of three draws. These rates do not predict future draws.

See the [analytics specification](../../specifications/analytics/analytics.md)
for the full contract, including empty datasets.
