# error@1

Every machine reports errors in one shape so every interface can show them the same way.

| Field | Meaning |
|---|---|
| `code` | dotted, stable identifier: `wire.type-mismatch`, `block.unknown`, `setting.invalid` |
| `message` | what is wrong, in one sentence |
| `where` | where it happened: `recipe › step 2` |
| `fix` | what to do about it |

In Python machines, an exception carrying an `.error` attribute with this dict is an `error@1`
error. Machines do not share an exception class (that would couple them); interfaces
recognise errors by shape.
