# Sample portfolio content

These fictional projects and illustrations are public test data. Use a disposable database and a separate test container for any uploads. Keep private content outside the public repository.

| Project | What to check |
| --- | --- |
| Alpine Rail | Two PNGs in gallery order. The board is the cover. |
| Field Manual Search | Ongoing project, no images, shared technologies and a reference link. |
| Station Energy Forecast | Draft without an organisation or links. Exclude it from public results. |

## Import contract

Each project directory matches its stable slug. Image paths are relative to that directory. Image and collection positions start at one and follow YAML order. Both collections contain the same two published projects in opposite order. Only Highlights is the default.

## Acceptance checks for the planned importer

1. Validate all projects and collection references before writing anything.
2. On an empty database expect three projects, two public results, two collections and four assignments. Reuse shared technologies.
3. Run the import again. Expect no extra rows, uploads or timestamp changes.
4. In a temporary copy, reverse the image list. Verify that the cover changes.
5. Replace a collection member with an unknown slug. Validation should fail before any write.
