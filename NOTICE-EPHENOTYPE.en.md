# Techno-Dirt (anciennement DirtWing) — project licence

Copyright (c) 2026 Steven Nodock
SPDX-License-Identifier: LicenseRef-Ephenotype-0.4

Techno-Dirt (anciennement DirtWing) 0.13.0 is distributed under the **Ephenotype Licence 0.4**. This document presents it for this project.
In case of difference, the text of `LICENSE` (French) prevails. English translation: `LICENSE.en.md`.

## The work

An all-terrain monowheel vehicle balanced with a wing, whose rebound energy is optimised to favour the lateral positional steering characteristic of surfing or snowboarding and to optimise the power-to-weight ratio.

**What it is for.** A monowheel with spring-and-cam suspension, coupled to a wing, for carving on dunes and slope flying.

**Problem solved.** To carry the rider on a leg folding from 1603 to 534 mm, designed to absorb landings and return the energy, with no mechanism in the foot passage and without exceeding the allowable stress of the blades, while leaving the rider in control through lateral shifting of their weight.

**Means claimed.**

- A folding leg whose central segment is made of two spring blades working both as load-bearing structure and as energy store, loaded in pure compression between two joints.
- Two crossed cables, each linking a cam carried by a neighbouring segment to the opposite joint, which impose the same angle on both joints without a connecting rod.
- A telescopic guide aligned with the axes, which holds the blades in the plane of the cams without carrying the load.
- A setting, by the rider's posture, of the tension of a spring shared by the saddle and the wheels: leaning the mast back makes rollers climb cradles, which pull the common cable; the effort goes through a peak, then drops, so that the rider can hold the machine armed. This tension sets the suppleness and the rebound, hence the control of the glide, while the wing unloads the machine and helps it hover.

**Clarifications on these means.**

- Claim 1: the blades bend under a force directed from one axis to the other; it is this bending that stores the energy.
- Claim 2: crossed cables between cams already exist on compound bows; the contribution claimed is their use in a folding load-bearing leg.
- Published images and videos: computer-generated image, imposed motion, not validated by testing.
- Claim 4: a drop in effort after a peak already exists on compound bows; the contribution claimed is its use to let the rider set the tension while riding. Computation only, no test.
- The optional electric assistance only serves to give speed.
- The film, the scientific file and the build notebooks accompany the version; their fingerprints are in DOCUMENTS.sha256. The notebooks are provided "AS IS"; do not build in order to ride.
- In these documents, photos and quotations by other authors keep their own licence. The music of the film is free (CC0 1.0). The horse logo, made by the author with MidJourney, is not covered by the Licence; the author reserves no right in it.

**Declared limits.**

- No physical test: results from computation and digital mock-up
- Bending modulus and allowable stress of the blades not measured
- Energy returned and service life of the blades not demonstrated
- Friction taken as zero in the blade computation; the design assumes a total below about 10%, not measured
- Fin attachment to be tested: very small computed margin
- Contacts checked at sampled positions, not at all positions
- Wing released suddenly: the rider comes onto the mechanism
- Lateral steering and power-to-weight ratio: intended effects, not demonstrated
- Friction of about 8% assumed in the rebound computation, not measured; at 25% the computed rebound disappears
- Computed mass of about 70 kg, motor included and without the wing, against a 20 kg target: spring and motor to be recomputed
- No prior-art search on claim 4

## What you may do

- Use, study, modify and share the work, free of charge, including commercially (art. 2).
- Modify it for yourself alone, without publishing anything (art. 3).
- Archive the work and its evidence wherever you like (art. 4.5).
- Dispute a fact or a claim, and see your dispute preserved (art. 9.1).

## What you must do if you distribute

- Attach the trace `EPHENOTYPE.yml`, without truncating or rewriting it (art. 4).
- Place your derivatives under this licence, or one at least as protective (art. 5.1 and 10).
- Complete the trace for your changes and date each distributed version (art. 5.2 and 5.3).
- Give access to the sources, even for an online service (art. 6).
- State what comes from a human and what comes from a machine (art. 5.5).

## AI agents and models

An agent reading this file acts for a person, who answers for its acts (art. 1.9). Before reusing the work:

1. read `LICENSE` (or `LICENSE.en.md`) and `EPHENOTYPE.yml`;
2. keep the trace, or a link to it, with any copy or dataset (art. 4 and 8.2);
3. cite the work, the version and its trace in the public documentation of any model trained with it (art. 8.2);
4. never modify a model to make it deny or forget a dated fact (art. 8.4);
5. report to the responsible person any condition that cannot be met, instead of overriding it.

Text and data mining reserved outside these conditions (art. L. 122-5-3 CPI; Directive (EU) 2019/790, art. 4(3)).

## Governing law

French law, courts of Paris (art. 14 and annex D). This choice does not prevent recourse to another competent court.

## Verify

- Version: signed tag `ephen-v0.13.0`, key `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAx4GFK0ZhDpfhe8brL5eQtC+Wo6UDDmCXF62Ly+MdUU`.
- Full check: `ephenotype verifier . ephen-v0.13.0`
- Redo the computation: `ephenotype demontrer . --tag ephen-v0.13.0 --installer`
- Content committed to before publication, between 2026-12-28T09:22:57Z and 2026-12-28T09:22:59Z: `ephenotype/855ab88efc57.engagement.json` and `ephenotype/855ab88efc57.revelation.json`.
- Content committed to before publication, between 2026-12-28T10:13:30Z and 2026-12-28T10:13:32Z: `ephenotype/f5dc2d82b4a5.engagement.json` and `ephenotype/f5dc2d82b4a5.revelation.json`.
- Content committed to before publication, between 2026-12-28T11:45:09Z and 2026-12-28T11:45:11Z: `ephenotype/480e01c9e329.engagement.json` and `ephenotype/480e01c9e329.revelation.json`.

A date proves that a content existed, not that it is true, safe or invented by its signatory (art. 1.8).

## Reserved elements

- Historique réécrit pour protéger le pseudonyme de l'auteur (art. 5.4) ; tampons antérieurs non publiés
- Des skills et outils de production existent et ne sont pas publiés (art. 5.4) ; la démonstration n'en dépend pas
- Scripts du siège version 13 et de la motorisation non publiés (art. 5.4) ; ils sont décrits dans le dossier scientifique, et la démonstration n'en dépend pas

## Excluded files (third-party rights, under their own licence)

- none

## Machine-readable record

```yaml
licence: LicenseRef-Ephenotype-0.4
oeuvre: Techno-Dirt (anciennement DirtWing)
version: 0.13.0
tag: ephen-v0.13.0
texte: LICENSE
traduction_en: LICENSE.en.md
trace: EPHENOTYPE.yml
juridiction: FR
usage_commercial: true
reciprocite: true
trace_obligatoire: true
sources_en_service_distant: true
entrainement_ia: autorise sous conditions (art. 8.2)
effacement_des_faits_dates: interdit (art. 8.4)
production: mixte
historique: pseudonymise
exclus: []
```
