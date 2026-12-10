**Unreleased**

* Migrated the Mimecast connector to the Splunk SOAR SDK. This version requires Splunk SOAR 7.0.0 or later. The package targets Python 3.13 and 3.15.
* The `get email` action now uses the native SOAR table. It accepts message details with omitted sections and preserves the vendor's delivery and recipient fields.
* `run query` and `find member` return an empty data list on a successful search with no matches. Their count or match status remains available in the action summary.
* `run query` preserves the instant in offset timestamps and treats timestamps without a timezone as UTC. List actions use the number of rows returned to enforce result limits.
* Test connectivity requests a fresh OAuth token. Actions report API errors without a traceback. The configured Mimecast API URL must respond directly without an HTTP redirect.
* `add member` and `remove member` validate that the member is an email address or domain before calling Mimecast.
* `unblocklist url` and `unallowlist url` now return a result object containing the API response. Playbooks reading the former nested result list should use the `action_result.data.*.data` path. The requested URL ID remains at `action_result.parameter.id`.
