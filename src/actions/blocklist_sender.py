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

from ..models import (
    Asset,
    BlocklistSenderOutput,
    BlocklistSenderParams,
    StatusSummary,
)
from ..consts import MIMECAST_API_PATH_SENDER_MANAGE
from ..helper import make_rest_call, parse_write_response


def blocklist_sender(
    params: BlocklistSenderParams, soar: SOARClient, asset: Asset
) -> BlocklistSenderOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_SENDER_MANAGE,
        data={"data": [{"sender": params.sender, "to": params.to, "action": "block"}]},
    )
    output = parse_write_response(BlocklistSenderOutput, response, first_row=True)
    soar.set_summary(StatusSummary(status="Successful block"))
    soar.set_message("Status: Successful block")
    return output
