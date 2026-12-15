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

from ..models import Asset, ListMembersOutput, ListMembersParams, MemberCountSummary
from ..consts import MIMECAST_API_PATH_GROUP_MEMBERS
from ..helper import paginate, parse_output, validate_integer


def list_members(
    params: ListMembersParams, soar: SOARClient, asset: Asset
) -> ListMembersOutput:
    response = paginate(
        asset,
        MIMECAST_API_PATH_GROUP_MEMBERS,
        data={"meta": {"pagination": {"pageToken": None}}, "data": [{"id": params.id}]},
        limit=validate_integer(params.page_size, "page_size"),
        data_key="groupMembers",
    )
    members = response.pop("data")
    count = len(members[0]["groupMembers"]) if members else 0
    output = parse_output(ListMembersOutput, {**response, "members": members})
    soar.set_summary(MemberCountSummary(num_group_members=count))
    soar.set_message(f"Num group members: {count}")
    return output
