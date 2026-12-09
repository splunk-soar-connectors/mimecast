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
from soar_sdk.exceptions import ActionFailure

from ..app import Asset, FindMemberOutput, FindMemberParams, StatusSummary, app
from ..consts import (
    DEFAULT_MAX_PAGES,
    DEFAULT_MAX_RESULTS,
    MIMECAST_API_PATH_GROUP_MEMBERS,
    MIMECAST_ERR_PAGINATION,
    MIMECAST_ERR_TYPE_ACTION_PARAMETER,
)
from ..helper import make_rest_call, next_page_token, parse_output, response_rows


@app.action(
    render_as="table",
    description="Finds a member of a specified Mimecast group",
    action_type="investigate",
    read_only=True,
    summary_type=StatusSummary,
)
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
                output = parse_output(FindMemberOutput, record)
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
