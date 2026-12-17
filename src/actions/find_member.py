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
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import (
    DEFAULT_MAX_PAGES,
    DEFAULT_MAX_RESULTS,
    MIMECAST_API_PATH_GROUP_MEMBERS,
    MIMECAST_ERR_PAGINATION,
    MIMECAST_ERR_TYPE_ACTION_PARAMETER,
)
from ..helper import make_rest_call, next_page_token, response_rows
from ..models import MetaOutput, MimecastOutput, StatusSummary


class FindMemberParams(Params):
    member: str = Param(
        description="The member to find",
        primary=True,
        cef_types=["email", "domain"],
        column_name="Member",
    )
    type: str = Param(
        description="The domain or email of the member to find",
        default="email",
        value_list=["email", "domain"],
    )
    id: str = Param(
        description="The Mimecast ID of the group to search",
        column_name="Mimecast Group ID",
        primary=True,
        cef_types=["mimecast group id"],
    )


class FindMemberOutput(MimecastOutput):
    type: str | None = OutputField(cef_types=[], example_values=["created_manually"])
    member: str | None = OutputField(cef_types=["email", "domain"])
    id: str | None
    domain: str | None = OutputField(
        cef_types=["domain"], example_values=["testxyz.com"]
    )
    emailAddress: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    internal: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    name: str | None = OutputField(cef_types=[])


def find_member(
    params: FindMemberParams, soar: SOARClient, asset: Asset
) -> list[FindMemberOutput]:
    member_key = {"email": "emailAddress", "domain": "domain"}.get(params.type)
    if member_key is None:
        raise ActionFailure(MIMECAST_ERR_TYPE_ACTION_PARAMETER)
    pagination = {"pageToken": None, "pageSize": DEFAULT_MAX_RESULTS}
    data = {"meta": {"pagination": pagination}, "data": [{"id": params.id}]}
    seen_tokens = set()
    for _ in range(DEFAULT_MAX_PAGES):
        response = make_rest_call(asset, MIMECAST_API_PATH_GROUP_MEMBERS, data=data)
        groups = response_rows(response.get("data"))
        records = response_rows(groups[0].get("groupMembers")) if groups else []
        for record in records:
            if record.get(member_key) == params.member:
                output = FindMemberOutput(**record)
                soar.set_summary(StatusSummary(status="Found Member!"))
                soar.set_message("Status: Found Member!")
                return [output]

        next_token = next_page_token(response)
        if not next_token:
            soar.set_summary(StatusSummary(status="Member does not exist"))
            soar.set_message("Status: Member does not exist")
            return []
        if next_token in seen_tokens:
            raise ActionFailure(MIMECAST_ERR_PAGINATION)
        seen_tokens.add(next_token)
        pagination["pageToken"] = next_token
    raise ActionFailure(MIMECAST_ERR_PAGINATION)
