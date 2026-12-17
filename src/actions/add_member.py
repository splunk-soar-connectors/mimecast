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
from ..consts import MIMECAST_API_PATH_GROUP_MEMBER_ADD, MIMECAST_SUCC_ADD_MEMBER
from ..helper import make_rest_call, member_filter, parse_write_response
from ..models import MimecastOutput, StatusSummary


class AddMemberParams(Params):
    member: str = Param(
        description="Domain or Email address of a user to add to a group",
        primary=True,
        cef_types=["email", "domain"],
    )
    id: str = Param(
        description="The Mimecast ID of the group to add to",
        primary=True,
        cef_types=["mimecast group id"],
    )


class AddMemberOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Email Added",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    domain: str | None = OutputField(
        column_name="Domain Added", cef_types=["domain"], example_values=["testxyz.com"]
    )
    folderId: str | None = OutputField(
        column_name="Group ID",
        cef_types=["mimecast group id"],
        example_values=[
            "eNoVzr0OgjAUQOF3uasMVv6EjUAQJKBGSWektwZFii1tJMZ3F_eTL-cDClstsWMQAn8VZo3lUNValXI7Z7f7PuVekuZ5Qd-7hGozy3jcHFe13UwZOcT0lPuP7mIix3XpFSzoWTNCyJteoQWtVpN4omwFw4WPz1VCIj9wgiU0KFUnBgiJBVz0DOV_wfFt4n1_fKEv7A"  # pragma: allowlist secret
        ],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNoVzU8LgjAYgPHvsqtCzRait5qp_bOYiB06OV9jaXth08ii756dH_g9H2JBDgZUTUKSDMn9OhPHG-ydU2nSg-zbBRN66WT0jPNs9Ksuj_xdUarte8QXbwRu-EXE65TyysaauEQOtscHGIk1TCTPs4iu_IAFU3uCsQo1CalLGuxqMJ3S7X_tBR5j3x_CFS1J"  # pragma: allowlist secret
        ],
    )
    internal: bool | None = OutputField(cef_types=[])


def add_member(
    params: AddMemberParams, soar: SOARClient, asset: Asset
) -> AddMemberOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_GROUP_MEMBER_ADD,
        data={"data": [{"id": params.id, **member_filter(params.member)}]},
    )
    output = parse_write_response(AddMemberOutput, response)
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_ADD_MEMBER))
    soar.set_message(f"Status: {MIMECAST_SUCC_ADD_MEMBER}")
    return output
