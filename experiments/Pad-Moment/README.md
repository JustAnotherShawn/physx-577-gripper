# The plate responds to friction that the loaded corners cannot supply

[Experiment index](../README.md) · Historical simulation notes · Pad-Moment

**The plate’s measured change in momentum agrees with the reported impulses from both jaws.** On one matched closing call, neither the CPU nor GPU plate motion fits a local dry-friction model at the measured normal loads. This remains true even if friction is free to redistribute between all eight contact sites. The result concerns the settling motion after a real touch. The original GPU launch involved a separate wrong-face contact.

## One comparison using motion alone for the friction demand

Both runs started at −0.30°. On call 146, the second jaw had already touched, both jaws were pushing, the plate was awake and the external load was zero. We used the observed change in plate translation and spin, the plate inertia and the reported normal impulses. We asked whether *any* direction and amount of friction up to 0.5 times the local normal impulse could produce the remaining change in momentum.

The same weighted sum of linear and angular impulse exposes the discrepancy on both backends. All columns are in µN·m·s. They are projections for this test, not the torque magnitude or energy. The vector was chosen after examining the data.

| Off run | Required by plate motion | From friction reports | Maximum at measured sites | Maximum allowing shifts | Remaining gap, conservative |
|---|---:|---:|---:|---:|---:|
| CPU | 11.764 | 11.763 | 6.582 | 8.355 | 3.408 |
| GPU with ROT V5 | 12.317 | 12.315 | 5.908 | 7.656 | 4.659 |

The expanded test raises the coefficient to 0.505 and allows every normal and friction application site to move together by up to 0.25 mm, independently for each contact. The last column uses the smallest demand across three inertia and damping calculations. Both tests retain reported normal weights and directions. They cannot rule out a different normal distribution in a coupled solve.

## How a single pad creates a large moment

On GPU call 206 at −0.25°, the right pad delivered all 3.67045 mN·s of normal impulse along the positive-Y edge at +28 mm. A friction anchor at −28 mm still carried 913.25 µN·s along Z on the jaw. At these two anchors the solver assigns equal limits from the shared normal budget. That allows substantial friction far from the normal load. On CPU +0.30° call 220 the left pad also has a large pressure-centred moment.

We checked those two individual jaw reports using a second model. It permits arbitrary compressive pressure anywhere inside an enlarged box enclosing the entire jaw. With coefficient 0.505, normal directions within 1° of the jaw axis and 1 mm of uncertainty on every reported location, neither jaw’s combined force and moment fits. This test uses the reported jaw wrench. The call 146 test above instead lets the two jaws share the required friction in any way compatible with the measured local normal impulses.

## How much reaches the plate

The two large pad contributions partly cancel. For example, on CPU call 220 the left and right friction moments about the plate centre give −45.302 and +47.924 µN·m·s along world X. The combined normal term was −0.465. Plate motion gives +2.156 after accounting for nominal damping, with a discrepancy below 0.001 µN·m·s. On GPU call 206 the two friction contributions were −30.379 and +26.357 with a +0.448 normal term. Motion gives −3.574 with discrepancy below 0.001 µN·m·s. A large moment about one pressure centre does not imply an equal net change in plate spin.

The calculations use instrumented native builds and one trajectory per setting. Off disables the experimental normal-gain and world-translation switches. Existing shared-point friction preparation and sleep changes remain on the CPU. The GPU uses the geometry and small-angle changes. These results do not establish incidence in pristine PhysX, a causal explanation for every tilt or the safety of a particular patch. The next check is whether distributing the friction limit with local pressure preserves real sliding, impact, load support and release.

## Included tables

[geometric.csv](geometric.csv) · [witness.csv](witness.csv)

Assisted by Codex
