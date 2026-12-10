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

from ..app import Asset, RemoveMemberOutput, RemoveMemberParams, StatusSummary, app
from ..consts import MIMECAST_API_PATH_GROUP_MEMBER_REMOVE, MIMECAST_SUCC_REMOVE_MEMBER
from ..helper import first_response_row, make_rest_call, member_filter, parse_output


@app.action(
    render_as="table",
    description="Remove a sender or domain from a Mimecast group",
    action_type="correct",
    summary_type=StatusSummary,
)
def remove_member(
    params: RemoveMemberParams, soar: SOARClient, asset: Asset
) -> RemoveMemberOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_GROUP_MEMBER_REMOVE,
        data={"data": [{"id": params.id, **member_filter(params.member)}]},
    )
    output = parse_output(
        RemoveMemberOutput, first_response_row(response, mutation=True), mutation=True
    )
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_REMOVE_MEMBER))
    soar.set_message(f"Status: {MIMECAST_SUCC_REMOVE_MEMBER}")
    return output
