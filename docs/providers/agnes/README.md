# Agnes API Documentation Snapshots

This directory stores local snapshots of Agnes API documentation for
architecture research and implementation verification.

## Snapshot Index

Snapshot date: **2026-06-13**

| Local snapshot | Original documentation |
| --- | --- |
| `snapshots/2026-06-13/agnes-image-2.0-flash.md` | <https://agnes-ai.com/doc/agnes-image-20-flash> |
| `snapshots/2026-06-13/agnes-image-2.1-flash.md` | <https://agnes-ai.com/doc/agnes-image-21-flash> |
| `snapshots/2026-06-13/agnes-video-v2.0.md` | <https://agnes-ai.com/doc/agnes-video-v20> |

The snapshot files preserve the copied documentation verbatim. Do not silently
edit them to match implementation behavior. Add a newer dated snapshot when the
official documentation changes.

## Verification Warning

The copied Agnes image documents contain potentially conflicting guidance about
the location of the I2I `image` field. Agnes Image 2.0 describes it as a
top-level field, while an Agnes Image 2.1 example places it inside
`extra_body`.

Treat documentation snapshots as research evidence, not as proof of live API
behavior. Before implementation, verify request placement, response shape, and
video task lifecycle with focused API probes, then record the verified contract
separately from these raw snapshots.
