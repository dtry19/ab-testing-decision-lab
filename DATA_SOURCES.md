# Data provenance and terms

- Author: Kevin Hillstrom, MineThatData.
- Primary challenge description: [MineThatData, March 2008 archive](https://blog.minethatdata.com/2008/03/?m=1), *MineThatData E-Mail Analytics And Data Mining Challenge*.
- Original CSV URL and SHA-256: [`data/manifest.json`](data/manifest.json). The source has 64,000 customer records and 12 columns.
- The publisher describes a 1:1:1 randomized email/no-email test with two-week follow-up. Pre-treatment customer attributes are separated from visit, conversion and spend outcomes.
- Raw data are downloaded locally and never committed. The publisher's HTTP endpoint is used with a pinned SHA-256 integrity check. This detects changed bytes; HTTP itself does not authenticate the publisher. No TLS checks are disabled.
- No explicit permissive dataset license was identified on the original release. The code's MIT license does not license source records or remove third-party rights. This educational analysis attributes the author and publishes only aggregate results and charts; do not assume unrestricted redistribution or commercial rights.
- Synthetic data appear only in unit tests and the explicitly labeled null-peeking simulation, never as historical experiment observations.
