# Dataset licences

Raw data is **never committed** (see `.gitignore`); DVC tracks prepared outputs only. Check each
licence yourself before training a model you publish or redistribute. Rows marked *unverified* were
not confirmed from the source when this file was written.

| Dataset | Used for | Licence / terms | Status |
|---|---|---|---|
| [Penn Action](https://dreamdragon.github.io/PennAction) | Pose fine-tuning (push-ups, sit-ups; 13 joints → COCO-17) | Academic dataset; read the terms on the project page | *unverified* |
| [RepCount](https://github.com/SvipRepetitionCounting/TransRAC) | Rep segmenter (`L1..Ln` Rep start/end frames) | Research dataset; read the terms in the repo | *unverified* |
| Multi-View Fitness (Mendeley Data) | Side-on vs 45° camera experiment E1 | CC BY 4.0 (per SPEC §6) | *unverified* |
| [COCO-Pose](https://cocodataset.org/#keypoints-2017) | Forgetting guard (COCO mAP must not drop more than 2) | Annotations CC BY 4.0; images keep their Flickr terms | *unverified* |
| PushupBench | Held-out evaluation | See source | *unverified* |
| Your own Fault Recordings (v1.1) | Learned judge, ground truth for No-count Reasons | Yours; get written consent from every Subject | n/a |

Model weights: Ultralytics YOLO26 is AGPL-3.0 (ADR 0002). A hosted service built on it must offer
its source to users; this repository is AGPL-3.0 for that reason.
