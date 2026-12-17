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
from pydantic import ConfigDict
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import MIMECAST_API_PATH_MESSAGE_SEARCH, MIMECAST_ERR_TIMESTAMP_INVALID
from ..helper import first_response_row, make_rest_call, response_rows
from ..models import MetaOutput, MimecastOutput


class EmailCountSummary(ActionOutput):
    num_emails: int


class RunQueryParams(Params):
    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)

    start: str | None = Param(
        description="YYYY-MM-DDTHH:MM:SS+0000 (Date and time of the earliest email to track)"  # pragma: allowlist secret
    )
    end: str | None = Param(
        description="YYYY-MM-DDTHH:MM:SS+0000 (Date and time of the latest email to track)"  # pragma: allowlist secret
    )
    search_reason: str | None = Param(description="Reason for tracking an email")
    message_id: str | None = Param(
        description="The Internet message ID of the message to track"
    )
    sender_ip: str | None = Param(
        description="Source IP address of an email to track",
        primary=True,
        cef_types=["ip"],
    )
    subject: str | None = Param(description="The subject of an email to track")
    from_: str | None = Param(
        description="Sending email address or domain of the emails to track",
        primary=True,
        cef_types=["email", "domain"],
        alias="from",
    )
    to: str | None = Param(
        description="Recipient email address or domain of the emails to track",
        primary=True,
        cef_types=["email", "domain"],
    )


class FromenvOutput(MimecastOutput):
    displayableName: str | None = OutputField(
        cef_types=["email"], example_values=["Domain postMaster address"]
    )
    emailAddress: str | None = OutputField(
        column_name="Sender", cef_types=["email"], example_values=["test@testxyz.com"]
    )


class FromhdrOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    displayableName: str | None = OutputField(
        cef_types=["email"], example_values=["Domain postMaster address"]
    )


class ToOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Recipient",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    displayableName: str | None = OutputField(
        cef_types=[], example_values=["Test name"]
    )


class RunQueryOutput(MimecastOutput):
    status: str | None = OutputField(cef_types=[], example_values=["held", "archived"])
    fromHdr: FromhdrOutput | None
    info: str | None = OutputField(
        column_name="Email Status",
        cef_types=[],
        example_values=[
            "Message Hold Applied - Spam Signature policy",
            "Indexed and archived",
        ],
    )
    fromEnv: FromenvOutput | None
    senderIP: str | None = OutputField(
        column_name="Sender IP", cef_types=["ip"], example_values=["8.8.8.8"]
    )
    to: list[ToOutput] | None
    id: str | None = OutputField(
        column_name="Email ID",
        cef_types=["mimecast email id"],
        example_values=[
            "eNpFjttKw0AURf9lXm2w00xmmiJCSawNhWpJZF6EMJeDBk1S56ZF_HcnFenr2Wevtb-RBeUNdBqt0FJuP3izf762_tO5bkc3de3uAi03VbXjX_cl9-FkiuPi8eopFW6LHwp-qNhb14Q1yTIu0Qz1YK14gdoJ521zOkLkvsK7vkQHDx6q6GM0wzPk-mFy20E7MD2Of8pbN_Zg1KindlHvS7xmOcljJpTrwt_ay72dSO0_oZ3PcXsjMZapojohAlRClhInIheQZCxli5RQTXJ8G4EBjO3GAa2mKcNZGPvo5xc8XFcV"  # pragma: allowlist secret
        ],
    )
    attachments: bool | None = OutputField(cef_types=[])
    detectionLevel: str | None = OutputField(cef_types=[], example_values=["relaxed"])
    meta: MetaOutput | None
    received: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    route: str | None = OutputField(cef_types=[], example_values=["inbound"])
    sent: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    spamScore: int | None = OutputField(cef_types=[], example_values=[0])
    subject: str | None = OutputField(
        cef_types=[], example_values=["Delivery Status Notification (Delay)"]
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
    outputs = [RunQueryOutput(**email) for email in emails]
    soar.set_summary(EmailCountSummary(num_emails=len(outputs)))
    soar.set_message(f"Num emails: {len(outputs)}")
    return outputs
