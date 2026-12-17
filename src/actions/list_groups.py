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
from ..consts import MIMECAST_API_PATH_GROUP_LIST
from ..helper import paginate
from ..models import MimecastOutput, PaginatedMetaOutput


class GroupCountSummary(ActionOutput):
    num_groups: int


class ListGroupsParams(Params):
    page_size: Annotated[int | None, Field(gt=0)] = Param(
        description="Number of results to request"
    )
    query: str | None = Param(description="A string to query for")
    source: str | None = Param(
        description="A group source to filter on, either 'cloud' or 'ldap'"
    )


class FoldersOutput(MimecastOutput):
    description: str | None = OutputField(
        column_name="Group", cef_types=[], example_values=["Relay", "Permitted senders"]
    )
    userCount: float | None = OutputField(
        column_name="Member Count", cef_types=[], example_values=[4]
    )
    id: str | None = OutputField(
        column_name="Group ID",
        cef_types=["mimecast group id"],
        example_values=[
            "eNoVzkELgjAYgOH_8l3zsnSJ3sakkiKNitHRtm8wnE02HUX037P7y8P7gYBy9mgUlBDug2j5sW9SJunAgiGxsHpTbev6IF67Sszx7fm4ble3tJv2pOHiXOe9uUaWUSoekIBV3Qil7mzABOQcJjegl07hwvPLqSIsL7JiCSP6YNwTSpKAdlah_y9keUro9wc8pS9q"  # pragma: allowlist secret
        ],
    )
    folderCount: int | None = OutputField(cef_types=[], example_values=[0])
    parentId: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNoVzs0KgkAUQOF3udsEm_xDd6JYEphSOi3c2MyVJHN0Rocievdsf-A7H1DIFokdhwBIbeZ3l3pZNVwTWVSTnlhp1aYbJ2l6pK99TBf9ltG4yzel1cwHcopokXqP7qJD23HoDQzoeTNC0Da9QgPYombxRMkExxWIzllMQs-3_TXUKFUnBgiIAa3oOcr_xPb7A7sYLvQ"  # pragma: allowlist secret
        ],
    )
    source: str | None = OutputField(cef_types=[], example_values=["cloud"])


class GroupsOutput(MimecastOutput):
    folders: list[FoldersOutput] | None
    query: str | None = OutputField(cef_types=[], example_values=["Senders"])
    source: str | None = OutputField(cef_types=[], example_values=["cloud"])


class ListGroupsOutput(MimecastOutput):
    groups: list[GroupsOutput] | None
    meta: PaginatedMetaOutput | None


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
        limit=params.page_size,
        data_key="folders",
    )
    groups = response.pop("data")
    count = len(groups[0]["folders"]) if groups else 0
    output = ListGroupsOutput(**{**response, "groups": groups})
    soar.set_summary(GroupCountSummary(num_groups=count))
    soar.set_message(f"Num groups: {count}")
    return output
