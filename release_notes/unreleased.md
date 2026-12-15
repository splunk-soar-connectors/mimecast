**Unreleased**

* Migrated the Mimecast connector to the Splunk SOAR SDK. This version requires Splunk SOAR 7.0.0 or later. The package targets Python 3.13 and 3.15.
* Added `make request` to call relative Mimecast API endpoints with the asset's OAuth credentials and TLS settings. The action returns the HTTP status code and response body.
* `get email` displays results in the native SOAR table in place of the custom email details view.
* Fixed `run query` to convert `start` and `end` timestamps with timezone offsets to UTC before searching.
* Fixed `list urls`, `list groups`, and `list members` to keep fetching available pages until the requested result limit is met, even when Mimecast returns a short page.
* `add member` and `remove member` now reject member values that are neither an email address nor a domain before calling Mimecast.
* `unblocklist url` and `unallowlist url` return Mimecast's URL rows directly in `action_result.data`. When Mimecast returns no rows, the result is `[]` instead of `[[]]`. The requested URL ID is available at `action_result.parameter.id`.
