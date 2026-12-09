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
from soar_sdk.abstract import SOARClient

from ..app import (
    Asset,
    EmailDetailsOutput,
    GetEmailOutput,
    GetEmailParams,
    StatusSummary,
    app,
)
from ..consts import MIMECAST_API_PATH_MESSAGE_GET, MIMECAST_SUCC_GET_EMAIL
from ..helper import first_response_row, make_rest_call, parse_output


def _email_details(output: GetEmailOutput) -> EmailDetailsOutput:
    queue = output.queueInfo
    recipient = output.recipientInfo
    message = recipient.messageInfo if recipient else None
    transmission = recipient.txInfo if recipient else None
    # Mimecast uses a list here, but some result variants use a single address.
    # Preserve the source field for playbooks and format only the table column.
    recipients = getattr(message, "to", None)
    if isinstance(recipients, list):
        recipients = ", ".join(
            address for address in recipients if isinstance(address, str)
        )

    return EmailDetailsOutput(
        subject=(queue.subject if queue else None)
        or (message.subject if message else None),
        sender=(queue.fromHeader if queue else None)
        or (message.fromHeader if message else None),
        recipients=recipients if isinstance(recipients, str) else None,
        status=(transmission.queueDetailStatus if transmission else None)
        or output.status,
        route=(queue.route if queue else None) or (message.route if message else None),
    )


@app.action(
    render_as="table",
    description="Returns message information for a tracked email",
    action_type="investigate",
    read_only=True,
    summary_type=StatusSummary,
)
def get_email(params: GetEmailParams, soar: SOARClient, asset: Asset) -> GetEmailOutput:
    response = make_rest_call(
        asset, MIMECAST_API_PATH_MESSAGE_GET, data={"data": [{"id": params.id}]}
    )
    row = first_response_row(response)
    output = parse_output(GetEmailOutput, {**row, "id": row.get("id") or params.id})
    output.message_details = _email_details(output)
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_GET_EMAIL))
    soar.set_message(MIMECAST_SUCC_GET_EMAIL)
    return output
