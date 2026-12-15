**Unreleased**

* Migrated the Mimecast connector to the Splunk SOAR SDK. This version requires Splunk SOAR 7.0.0 or later. The package targets Python 3.13 and 3.15.
* Added `make request` to call relative Mimecast API endpoints with the asset's OAuth credentials and TLS settings. The action returns the HTTP status code and response body.
* `get email` displays results in the native SOAR table in place of the custom email details view.
* Fixed `run query` to convert `start` and `end` timestamps with timezone offsets to UTC before searching.
* Fixed `list urls`, `list groups`, and `list members` to keep fetching available pages until the requested result limit is met, even when Mimecast returns a short page.
* The connector no longer follows HTTP redirects. Configure the asset with a Mimecast API URL that responds directly.
* `add member` and `remove member` now reject member values that are neither an email address nor a domain before calling Mimecast.
* **Breaking change for playbooks using `unblocklist url` or `unallowlist url`.** Previously, the first item in `action_result.data` was Mimecast's `data` array. The first item is now a response object with its own `data` field. For a successful deletion with an empty Mimecast `data` array, `action_result.data` changes from `[[]]` to `[{"data": [], "meta": {"status": 200.0}, "fail": []}]`. To read the inner array, migrate from the items at `action_result.data.*` to `action_result.data.*.data`.
