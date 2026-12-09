# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from datetime import UTC

from dateutil import parser
from soar_sdk.abstract import SOARClient
from soar_sdk.exceptions import ActionFailure

from ..app import Asset, EmailCountSummary, RunQueryOutput, RunQueryParams, app
from ..consts import MIMECAST_API_PATH_MESSAGE_SEARCH, MIMECAST_ERR_TIMESTAMP_INVALID
from ..helper import first_response_row, make_rest_call, parse_output, response_rows


@app.action(
    render_as="table",
    description="Get emails across the Mimecast platform",
    action_type="investigate",
    read_only=True,
    summary_type=EmailCountSummary,
    verbose="Either from, to, subject, or sender_ip parameter must be filled out.",
)
def run_query(
    params: RunQueryParams, soar: SOARClient, asset: Asset
) -> list[RunQueryOutput]:
    query = {}
    if params.message_id:
        query["messageId"] = params.message_id
    if params.search_reason:
        query["searchReason"] = params.search_reason
    advanced = {
        target: value
        for target, value in (
            ("from", params.from_),
            ("to", params.to),
            ("subject", params.subject),
            ("senderIp", params.sender_ip),
        )
        if value
    }
    if advanced:
        query["advancedTrackAndTraceOptions"] = advanced
    for target, value in (("start", params.start), ("end", params.end)):
        if value:
            try:
                parsed = parser.parse(value)
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=UTC)
                query[target] = parsed.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S%z")
            except (ValueError, OverflowError) as error:
                raise ActionFailure(
                    MIMECAST_ERR_TIMESTAMP_INVALID.format(
                        key=target.capitalize(), error="Expected a valid date and time"
                    )
                ) from error

    response = make_rest_call(
        asset, MIMECAST_API_PATH_MESSAGE_SEARCH, data={"data": [query]}
    )
    emails = response_rows(first_response_row(response).get("trackedEmails"))
    outputs = [parse_output(RunQueryOutput, email) for email in emails]
    soar.set_summary(EmailCountSummary(num_emails=len(outputs)))
    soar.set_message(f"Num emails: {len(outputs)}")
    return outputs
