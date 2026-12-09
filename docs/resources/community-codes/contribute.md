---
title: List your code
description: How to list your research software in the CCP-AHC Community Codes Directory, using a codemeta.json in your own repository.
render_macros: false
---

# List your code

The [Community Codes Directory](index.md) describes research software, pipelines and workflows from the CCP-AHC community. Each entry is built from a [CodeMeta](https://codemeta.github.io/) file: a `codemeta.json` that describes the software in a standard, machine-readable way.

The best place for that file is **your own repository**. When your repository has a `codemeta.json`, we treat it as the canonical description of your code. The directory follows it, and when you update it, the directory picks up the change. The same file also helps software catalogues, archives such as Software Heritage, and citation tools describe your work.

## How to list your code

1. **Add a `codemeta.json` to your repository**, at the root of the default branch. The easiest way to create one is the [CodeMeta generator](https://codemeta.github.io/codemeta-generator/), which writes CodeMeta 3.0, the version we use. Check it includes the [required fields](#required-fields).
2. **Tell us about it** by opening a ["List my code" issue](https://github.com/ccpahc/ccpahc.github.io/issues/new?template=list-community-code.yml) on our GitHub repository, giving your repository's URL. The issue is public, so please don't include email addresses in it.
3. **We review it.** We check the file against the requirements below and may ask questions in the issue. Once it passes, your code appears in the directory, usually with the next update of the site.
4. **Keep it up to date.** When you change your `codemeta.json`, for example for a new release, the directory follows after a short review. You don't need to tell us again.

If you can't add a file to your repository, or would rather we did the work, use the [Call for Research Software](../../activities/codes-eoi.md) form instead. We'll draft a description from public information and check it with you.

## Required fields

Your `codemeta.json` must use the CodeMeta 3.0 context and include:

| Field | What it holds |
|---|---|
| `@context` | `"https://w3id.org/codemeta/3.0"` |
| `@type` | `"SoftwareSourceCode"` |
| `name` | The software's name |
| `description` | A sentence or short paragraph saying what it does |
| `license` | An SPDX licence URL, e.g. `"https://spdx.org/licenses/MIT"` |
| `author` | One or more people or organisations, with `givenName` and `familyName` for people |
| `codeRepository` | The repository URL |

We also recommend `version`, `keywords`, `programmingLanguage`, `readme`, `maintainer`, `developmentStatus` and, if there is a paper about the software, `referencePublication`. The more you include, the more useful the entry is to others.

### `@id` and the short name

You don't need to set `@id`. If it's missing, we use your repository URL. If you do set one, it must be the same as `codeRepository`.

The `identifier` field becomes your page address in the directory, `/resources/community-codes/<identifier>/`, so it should be short, with lowercase letters, digits and hyphens. If yours doesn't fit, or is missing, we'll agree one with you in the issue. Once your code is listed, we keep its short name even if your file changes it, so that links to your page keep working.

## A minimal example

```json
{
    "@context": "https://w3id.org/codemeta/3.0",
    "@type": "SoftwareSourceCode",
    "name": "Your Code",
    "identifier": "your-code",
    "description": "What your software does, in a sentence or two.",
    "license": "https://spdx.org/licenses/MIT",
    "codeRepository": "https://github.com/your-organisation/your-code",
    "author": [
        {
            "@type": "Person",
            "givenName": "Ada",
            "familyName": "Lovelace",
            "@id": "https://orcid.org/0000-0000-0000-0000"
        }
    ],
    "keywords": ["digital humanities", "text analysis"],
    "programmingLanguage": "Python",
    "version": "1.0.0"
}
```

Using an [ORCID](https://orcid.org/) as a person's `@id`, as above, lets the directory recognise the same person across codes.

## Privacy

The directory is public. We publish the contents of your `codemeta.json` **except email addresses, which we always remove**. To correct or remove an entry, open an issue or [contact the project team](../../index.md#contact).
