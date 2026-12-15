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

from ..models import Asset, AddMemberOutput, AddMemberParams, StatusSummary
from ..consts import MIMECAST_API_PATH_GROUP_MEMBER_ADD, MIMECAST_SUCC_ADD_MEMBER
from ..helper import make_rest_call, member_filter, parse_write_response


def add_member(
    params: AddMemberParams, soar: SOARClient, asset: Asset
) -> AddMemberOutput:
    response = make_rest_call(
        asset,
        MIMECAST_API_PATH_GROUP_MEMBER_ADD,
        data={"data": [{"id": params.id, **member_filter(params.member)}]},
    )
    output = parse_write_response(AddMemberOutput, response, first_row=True)
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_ADD_MEMBER))
    soar.set_message(f"Status: {MIMECAST_SUCC_ADD_MEMBER}")
    return output
