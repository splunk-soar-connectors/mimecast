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

from ..app import Asset, GroupCountSummary, ListGroupsOutput, ListGroupsParams, app
from ..consts import MIMECAST_API_PATH_GROUP_LIST
from ..helper import paginate, parse_output, validate_integer


@app.action(
    render_as="table",
    description="Lists all Mimecast groups matching the requested search criteria",
    action_type="investigate",
    read_only=True,
    summary_type=GroupCountSummary,
    verbose="The page_size parameter limits the total number of groups returned.",
)
def list_groups(
    params: ListGroupsParams, soar: SOARClient, asset: Asset
) -> ListGroupsOutput:
    filters = {
        key: value
        for key, value in (("query", params.query), ("source", params.source))
        if value is not None
    }
    response = paginate(
        asset,
        MIMECAST_API_PATH_GROUP_LIST,
        data={
            "meta": {"pagination": {"pageToken": None}},
            "data": [filters] if filters else [],
        },
        limit=validate_integer(params.page_size, "page_size"),
        data_key="folders",
    )
    groups = response.pop("data")
    count = len(groups[0]["folders"]) if groups else 0
    output = parse_output(ListGroupsOutput, {**response, "groups": groups})
    soar.set_summary(GroupCountSummary(num_groups=count))
    soar.set_message(f"Num groups: {count}")
    return output
