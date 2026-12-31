# A settled plate can sleep and wake with little rotation

[Experiment index](../README.md) · Historical simulation notes · Sleep-Quiet

In this 4 ms simulation, the GRIPBIAS GPU run starting at −0.25° slept 14 calls later than the original. The grip remained asleep for 96 ms before the same +0.1 N vertical load woke it. Its peak pitch speed during the hold fell from 2998.76 to 33.30 µrad/s. Continuous wake was unnecessary for this reduction.

Only the two wake counters changed. We set both to 0.062 s before call 210. All 12 histories matched through PRE 210 and slept at POST 226. Every plate and jaw pose matched the corresponding uninterrupted KEEPGRIP pose bit for bit at that instant. All remained asleep through PRE 250. All 36 histories including references retained paired support throughout 250–309 and passed the free pulse.

| Negative start, GRIPBIAS GPU | Original | Later sleep | Continuous wake |
|---|---:|---:|---:|
| First sleep before load | 212 | 226 | None |
| Pitch before load, µrad | −19.050 | −0.169 | −0.169 |
| Pitch rate at 250, µrad/s | +2998.76 | +33.30 | −8.61 |
| Maximum overlap on 250–309, µm | 0.880 | 0.639 | 0.599 |
| Peak plate kinetic energy on 250–309, nJ | 233.74 | 0.039 | 0.007 |
| Peak absolute rate on 210–309, µrad/s | 3452.52 | 7446.04 | 7446.04 |

The target passed the advance sleep, pose, speed and overlap predictions. The normal impulse centres on the two pads had differed in height by 33.20 mm on the original wake call. Here they differed by 0.648 mm. The normal Y angular impulse was +1.588 µN·m·s, friction supplied −1.274 and measured angular momentum changed by +0.314. The later wake released a nominal 56.80 nJ of drive spring energy and added about 0.039 nJ of kinetic energy to the plate and jaws. The endpoint estimates leave room for losses. They cannot establish passivity within a call.

## Costs of an unconditional delay

The plate was moving faster during the earlier settling phase than at the original wake. The uninterrupted swing at 212 reached 816 nJ. Over 210–309 the target's pitch rate RMS increased from 676 to 1034 µrad/s. Peak overlap over the whole trajectory remained 1.331 µm.

Other controls worsened. In the positive CPU start the peak hold rate rose from 982 to 1284 µrad/s. In the negative CPU start the magnitude of final pitch grew from 0.00429° to 0.01055°. In both tilted ROT V5 GPU starts final pitch magnitude exceeded 0.0025° after originally staying below 0.000025°. Estimated hold losses were negative in all three ROT V5 GPU trials, including the references.

The next comparison grants a finite deferral only when the normal gaps are still changing at fixed sites on the jaws. It must preserve the untriggered cases and check for early and late costs. The timing experiment establishes a cause of the wake transient in this setup. It does not validate a general solver change or settle the original 10 mm issue.

## Included tables

[sleepquiet_cases.csv](sleepquiet_cases.csv) · [sleepquiet_match.csv](sleepquiet_match.csv) · [sleepquiet_moment.csv](sleepquiet_moment.csv) · [sleepquiet_thresholds.csv](sleepquiet_thresholds.csv) · [sleepquiet_windows.csv](sleepquiet_windows.csv)

Assisted by Codex
