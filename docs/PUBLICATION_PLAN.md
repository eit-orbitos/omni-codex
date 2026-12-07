# Omni-CodeX 1.4.1-rc1 — publication plan

This document describes the publication workflow for **Omni-CodeX: Descriptive
Ratings Pilot**, a candidate software package by Toni Mladenovski and Mihail Mladenski. It is not a
validated research instrument. `NOT_PROOF` applies to this package and its
results. External review status is recorded separately in the package's review
evidence; this plan does not assert that a Kimi or Gemini review was completed.

## Verified preflight snapshot

The read-only preflight on **2026-12-07** established the following:

- The GitHub connector authenticated as **`eit-orbitos`**.
- Searching for `user:eit-orbitos omni` returned no repository.
- The owner's accessible repository listing contained 43 repositories; none
  had `omni` or `codex` in its name. A dedicated destination was therefore not
  verified by this preflight. This is not a claim that no repository exists in
  another organization or an unconnected installation.
- No repository, commit, release, Zenodo record, DOI, or ORCID work was created
  during this preflight.
- No unrelated NOVA Q or K2 repository was selected as a destination.

These statements describe the preflight observation, not the current live
publication state. Any subsequent publication must be recorded with its actual
repository URL, commit, release, record URL, and DOI in the release evidence.

## License and citation metadata

### Subsequent repository and account checks

The dedicated public repository was subsequently created and verified at
https://github.com/eit-orbitos/omni-codex. The main branch will carry the
verified candidate files. The exact source commit belongs in the publication
receipt delivered after upload, because a commit cannot contain its own hash.

Zenodo and ORCID account checks encountered sign-in pages. No Zenodo record,
reserved or registered DOI, or ORCID work has been created by this task.
Publishing the GitHub candidate does not change those two pending statuses.
The GitHub release/tag can follow successful Zenodo setup; alternatively use
the manual deposit path for a verified source snapshot. Do not infer that an
existing GitHub commit is already archived by Zenodo.

The package's `LICENSE` is an exact copy of the V1.3 baseline's **EIT SAFE
RESEARCH LICENSE** text. The inspected baseline does not contain PolyForm
Noncommercial or Creative Commons license terms. No replacement license has
been selected and no standard SPDX identifier is asserted for the custom text.

Zenodo's deposit form supports a custom license with a title, description, and
optional link. When depositing this package, enter the existing custom license
and its exact text; do not retain the form's default CC-BY license by accident.
See [Zenodo: Licenses and rights](https://help.zenodo.org/docs/deposit/describe-records/licenses/).

`CITATION.cff` contains the software title, version, both authors' names, and verified
repository URL. It omits unverified DOI and ORCID identifiers and release dates.
Add those only when the corresponding publication actually exists. The citation metadata is not a
declaration of human peer review or scientific validation.

Zenodo documents that `.zenodo.json` takes precedence over `CITATION.cff` if
both files are present. Keep them consistent if a Zenodo JSON file is added.
See [Zenodo: CITATION.cff file](https://help.zenodo.org/docs/github/describe-software/citation-file/)
and [Zenodo: Zenodo JSON file](https://help.zenodo.org/docs/github/describe-software/zenodo-json/).

## Publication sequence

1. **Finalize the candidate contents.** Run the documented software checks,
   retain the actual test output, and generate the file manifest and archive
   SHA-256. Label synthetic examples and the proposed rating-pilot protocol
   clearly. Record the actual external review status.
2. **Establish the GitHub destination.** Verify the intended dedicated
   repository under `eit-orbitos`, or create one within the already authorized
   publication task. Commit the verified files and retain the resulting commit
   identifier. Do not substitute an unrelated project repository.
3. **Enable the repository in Zenodo.** Connect the GitHub account if required,
   synchronize repositories, and enable the intended repository before creating
   the release. Zenodo states that new releases from enabled repositories are
   automatically ingested and archived.
4. **Create the GitHub release.** Use the actual version and candidate status,
   attach the verified artifacts as appropriate, and record the release URL.
   Wait for Zenodo processing; a release click alone does not verify a DOI.
5. **Verify the Zenodo record.** Check the archived source, title, version,
   both authors, description, and custom license. Record the actual DOI and record
   URL. If the automated path cannot represent the selected metadata, use the
   manual deposit workflow below rather than silently substituting metadata.
6. **Add the published work to ORCID.** Use the verified DOI to retrieve the
   work, inspect its imported fields and visibility, and save the entry. Record
   the observed result. Do not invent an ORCID iD or add a placeholder DOI.

Official workflow references:

- [Zenodo: Enable a repository](https://help.zenodo.org/docs/vcs/enable-repository/)
- [Zenodo: Archive a release from GitHub or GitLab](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/)
- [ORCID: Add works using an identifier](https://support.orcid.org/hc/en-us/articles/360022298153-Add-works-using-an-identifier)

## Manual Zenodo deposit alternative

If the GitHub integration cannot complete the deposit, prepare a manual upload
from the verified release archive. Select **Software**, retain the candidate
description and the existing custom license, and check the record before
publishing. For Software Heritage archival, Zenodo's manual software guide
specifies one compressed source archive in the record. A DOI reserved for a
draft is registered only when the record is published.

- [Zenodo: Upload software manually](https://help.zenodo.org/docs/vcs/archive-software/manual-upload/)
- [Zenodo: Create new upload](https://help.zenodo.org/docs/deposit/create-new-upload/)

## Evidence to retain after publication

Record the source commit, release tag and URL, archive filename and SHA-256,
Zenodo record URL and DOI, and the observed ORCID entry. Keep the distinction
between software verification, AI-assisted review, human research data, and
scientific validation explicit. Do not mark a platform step complete until its
result has been observed.
