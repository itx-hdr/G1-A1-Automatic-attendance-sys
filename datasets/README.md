# Supplied student photos

Database.zip was supplied locally by the user and extracted without modifying the photos. It contains 60 JPEGs, 20 filename person labels and Front/Left/Right views. Filename views are not measured pose angles. No independent usability or recognition ground truth is available.

The exact file dimensions and SHA256 hashes are recorded in each private evaluation run's manifest.json. Photos, hashes associated with named students, crops, tensors and generated evidence remain local and are excluded from source control. The archive is not downloaded from the internet. Do not treat three views from one session or derived degradation probes as independent people.

Use quality_labels_template.csv for a new manual labeling exercise. Do not fill its decisions from the algorithm's outputs. See documentation/DATA_AND_READINESS_GAPS.md for the collection and held-out validation protocol.
