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
from typing import Annotated

from pydantic import Field
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import MIMECAST_API_PATH_GROUP_MEMBERS
from ..helper import paginate
from ..models import MimecastOutput, PaginatedMetaOutput


class MemberCountSummary(ActionOutput):
    num_group_members: int


class ListMembersParams(Params):
    page_size: Annotated[int | None, Field(gt=0)] = Param(
        description="Number of results to request"
    )
    id: str = Param(
        description="Mimecast ID of the group to return",
        primary=True,
        cef_types=["mimecast group id"],
    )


class GroupmembersOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Email Address",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["testxyz.com"]
    )
    internal: bool | None = OutputField(cef_types=[])
    name: str | None = OutputField(cef_types=[])
    type: str | None = OutputField(cef_types=[], example_values=["created_manually"])


class MembersOutput(MimecastOutput):
    groupMembers: list[GroupmembersOutput] | None


class ListMembersOutput(MimecastOutput):
    members: list[MembersOutput] | None
    meta: PaginatedMetaOutput | None


def list_members(
    params: ListMembersParams, soar: SOARClient, asset: Asset
) -> ListMembersOutput:
    response = paginate(
        asset,
        MIMECAST_API_PATH_GROUP_MEMBERS,
        data={"meta": {"pagination": {"pageToken": None}}, "data": [{"id": params.id}]},
        limit=params.page_size,
        data_key="groupMembers",
    )
    members = response.pop("data")
    count = len(members[0]["groupMembers"]) if members else 0
    output = ListMembersOutput(**{**response, "members": members})
    soar.set_summary(MemberCountSummary(num_group_members=count))
    soar.set_message(f"Num group members: {count}")
    return output
