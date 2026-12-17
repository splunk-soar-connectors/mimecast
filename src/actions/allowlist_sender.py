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
from soar_sdk.action_results import OutputField
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import MIMECAST_API_PATH_SENDER_MANAGE
from ..helper import make_rest_call, parse_write_response
from ..models import MimecastOutput, StatusSummary


class AllowlistSenderParams(Params):
    sender: str = Param(
        description="The email address of the sender to allow",
        primary=True,
        cef_types=["email"],
    )
    to: str = Param(
        description="The email address of the recipient",
        primary=True,
        cef_types=["email"],
    )


class AllowlistSenderOutput(MimecastOutput):
    sender: str | None = OutputField(
        column_name="Permitted Sender",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    to: str | None = OutputField(
        column_name="Recipient",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "MTOKEN:eNqrVipOTS4tSs1MUbJSsixNyonyDYtINTKqTMvzKQjwyo3MKTNzcfP09A6vcHcJLy2rLHIuMArQDjVOLPEw9HcOD_Q0z84MKXM0MTUNT1LSUUouLS7Jz00tSs5PSQWa6Bzs52LoaG5pYgmUK0stKs7Mz1OyMtRRyk3MK07NSwFZa2RobFYLAA6zK7o"  # pragma: allowlist secret
        ],
    )
    type: str | None = OutputField(cef_types=[], example_values=["Permit"])


def allowlist_sender(
    params: AllowlistSenderParams, soar: SOARClient, asset: Asset
) -> AllowlistSenderOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_SENDER_MANAGE,
        data={"data": [{"sender": params.sender, "to": params.to, "action": "permit"}]},
    )
    output = parse_write_response(AllowlistSenderOutput, response)
    soar.set_summary(StatusSummary(status="Successful permit"))
    soar.set_message("Status: Successful permit")
    return output
