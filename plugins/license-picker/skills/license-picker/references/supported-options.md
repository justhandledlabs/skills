# Supported Options

Supported ids: mit, apache-2.0, bsd-3-clause, bsd-2-clause, gpl-3.0, mpl-2.0, unlicense.

This package fills bundled templates; it does not guarantee complete license text for every option. GPL-3.0 and MPL-2.0 are explicitly notice-only. Other templates also require review. No license is selected for the user. It is not legal advice.

Stdout is the default. --write creates LICENSE or the explicit --output path. Existing targets require --force. Creation uses exclusive mode; failed new-file writes can leave a partial newly created file, so inspect any failed operation. Forced replacement stages bytes in the same directory, flushes them, checks for changed source bytes and replaces the target. Observed symbolic-link/junction paths, nonregular, multiply-linked and read-only existing targets are refused. Original files are not truncated by staging failures.

This is not race-free against concurrent writers, not a crash-durability guarantee and not an ACL/ownership/extended-attribute preservation tool. Basic file mode is preserved on replacement; keep a backup for special metadata. Cleanup failures may leave a temporary file. Unreadable input, invalid types, unknown IDs and caught write errors return exit 2 with CANNOT_GENERATE.
