# Recovery

Build a fresh directory from verified mirrors of the main and content repositories and their full commit IDs. Keep the current notice ledger and checksum independently. Refuse recovery without that ledger. Reapply every later hold or withdrawal before a build. Compare the regenerated files, checksums, counts, versions, archive paths, both languages and downloads. Never publish a stale build as a rollback.

When a source is unavailable, keep the last verified release for ordinary failures. For an urgent removal use python tools/build.py --maintenance in an isolated checkout and deploy only the minimal notice, or unpublish the project site. Revoke exposed credentials promptly. Inspect Git history, forks, mirrors, logs and cached copies separately. Changes to history or visibility require separate authorization.

After each publication back up every repository and the latest notice ledger to separate encrypted media. Back up private approvals separately each day. Keep recovery keys apart. Rehearse quarterly in a fresh directory. The target is the most recent verified release, at most 24 hours of ledger loss and one business day for local read-only recovery. Mail, account settings and remote uptime are separate.
