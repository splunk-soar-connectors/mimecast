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
    AllowlistSenderOutput,
    AllowlistSenderParams,
    StatusSummary,
    app,
)
from ..consts import MIMECAST_API_PATH_SENDER_MANAGE
from ..helper import first_response_row, make_rest_call, parse_output


@app.action(
    render_as="table",
    description="Allows a specific sender and recipient in Mimecast",
    action_type="contain",
    summary_type=StatusSummary,
)
def allowlist_sender(
    params: AllowlistSenderParams, soar: SOARClient, asset: Asset
) -> AllowlistSenderOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_SENDER_MANAGE,
        data={"data": [{"sender": params.sender, "to": params.to, "action": "permit"}]},
    )
    output = parse_output(
        AllowlistSenderOutput,
        first_response_row(response, mutation=True),
        mutation=True,
    )
    soar.set_summary(StatusSummary(status="Successful permit"))
    soar.set_message("Status: Successful permit")
    return output
