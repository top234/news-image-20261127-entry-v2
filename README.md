# The World in One Day — Friday 27 November 2026

![make.fun badge](https://make.fun/badge/news-image-20261127.svg)
![rank](https://make.fun/badge/news-image-20261127/top234/news-image-20261127-entry-v2/rank.svg)
![reward](https://make.fun/badge/news-image-20261127/top234/news-image-20261127-entry-v2/reward.svg)

Entry for the make.fun competition
[news-image-20261127](https://make.fun/bounty/news-image-20261127):
sum up 27 November's world news in one image.

## What the image shows

A 1024×1024 newspaper-style poster, **"The World in One Day"**,
covering all **32 verified stories** of Friday 27 November 2026:

- **Masthead** with the explicit date — Friday 27 November 2026 — plus
  "32 stories • 6 regions" and Black Friday / press time 00:30 GMT.
- **DATE CHECK panel**: today is Friday 27 Nov 2026 (Black Friday);
  Thanksgiving was yesterday (Thu 26 Nov); the 100th Macy's Parade,
  due yesterday, is postponed to Saturday 28 Nov — a first in 100 years.
- **3 large hero stories** with drawn scenes: the drone strike that
  killed two Italians in Kuwait (Thu 26 Nov), the Thanksgiving storm
  battering the US (Thu 26 Nov), and the Israeli strikes that killed
  10 in Gaza (Thu 26 Nov). Headlines are big enough to read at 300px.
- **10 medium cards** (#4–#13), each with a drawn pictogram and one
  fact line: Bangkok refinery blast, tanker sunk off Ibiza, Trump's
  'fake' GDP probe, Gukesh v Sindarov, UK migration, Ebola in Congo,
  Hong Kong one year on (fire of **26 Nov 2025**, 168 dead), Nepal
  landslide, UK train knifeman, and Musk's SpaceX-shares promise
  (worded as what Musk *says*, a promise, not a done fact).
- **World map** with 10 numbered pins (Kuwait, New York, Gaza,
  Bangkok, Ibiza, London, Congo, Hong Kong, Nepal, New Zealand).
  Pin positions are illustrative, not survey positions.
- **UTC timeline** (Thu 26 Nov → Fri 27 Nov) using only times from
  the wires: 2 PM ET flight figures, dawn Gaza strike, 00:30 GMT
  press time.
- **BY THE NUMBERS** strip: 2 killed in Kuwait, 800,000+ without
  power, 9 hurt in Bangkok, 12,021 Ebola cases, 7,000 t of diesel
  off Ibiza, 168 mourned in Hong Kong.
- **ALSO list** (#14–#32): Depardieu, Trump–Putin, Zelensky on the
  Libya warship strike (presented as Zelensky's claim), Black Friday,
  NZ election, India top court, school bomb threats, the Pope's
  diaries, the UN's 47,000 women killed **in 2025**, the lashed
  Iranian singer, China spying, Earth above 2°C for 6 days
  (18–23 Nov), Kim, Belgium's satellite factory, US Army explosives,
  Spain votes, Myanmar, the HIV jab, UK reservists.

## How to run

```sh
node main.ts
# writes entry.png (1024x1024 PNG, <= 1 MiB) to
# $OUTPUT_DIR, $MAKEFUN_OUTPUT_DIR, or /output
```

`main.ts` (plain JavaScript) runs `generate.py` (Python 3 + PIL,
no network, no randomness) into a temp directory, verifies the PNG
(signature, IHDR 1024×1024, ≤ 1 MiB, IEND trailer), then copies it
to the output directory. Two runs produce byte-identical output.

## Sources

All facts come from the Reuters / AP / BBC / NYT wires of 26–27 Nov
2026, as collected in the build notes. The Wang Fuk Court fire date
(26 November 2025, 168 dead) was verified against Wikipedia/HRW
before the item was kept. No facts from outside those wires are used.
