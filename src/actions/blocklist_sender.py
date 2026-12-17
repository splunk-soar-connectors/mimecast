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
from ..models import MetaOutput, MimecastOutput, StatusSummary


class BlocklistSenderParams(Params):
    sender: str = Param(
        description="The email address of the sender to block",
        primary=True,
        cef_types=["email"],
    )
    to: str = Param(
        description="The email address of the recipient",
        primary=True,
        cef_types=["email"],
    )


class BlocklistSenderOutput(MimecastOutput):
    sender: str | None = OutputField(
        column_name="Blocked Sender",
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
            "MTOKEN:eNoVzU0LgjAcgPHv8r8myNQlelNHOYRMLNbBi7odRjhjb_RC3z07P_B7PmDE7LSQHHJo_PKueyTNEKqOtzdcl2Vih3BPDpQ27HkkzPmXrh7ReXeNR1ujtmIdTe_y4osEYzZBALMzdl2EnlcuNrPqTwQVaZZkW_NCG7kqyFEAy6iMUPw_jlCMvz8iLiut"  # pragma: allowlist secret
        ],
    )
    meta: MetaOutput | None
    type: str | None = OutputField(cef_types=[], example_values=["Block"])


def blocklist_sender(
    params: BlocklistSenderParams, soar: SOARClient, asset: Asset
) -> BlocklistSenderOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_SENDER_MANAGE,
        data={"data": [{"sender": params.sender, "to": params.to, "action": "block"}]},
    )
    output = parse_write_response(BlocklistSenderOutput, response)
    soar.set_summary(StatusSummary(status="Successful block"))
    soar.set_message("Status: Successful block")
    return output
