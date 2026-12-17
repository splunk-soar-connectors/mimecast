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
from ..consts import MIMECAST_API_PATH_URL_GET_ALL
from ..helper import paginate
from ..models import MetaOutput, MimecastOutput


class UrlCountSummary(ActionOutput):
    num_urls: int


class ListUrlsParams(Params):
    max_results: Annotated[int | None, Field(gt=0)] = Param(
        description="Max results to return"
    )


class ListUrlsOutput(MimecastOutput):
    action: str | None = OutputField(
        column_name="Action", cef_types=[], example_values=["block"]
    )
    scheme: str | None = OutputField(
        column_name="Scheme", cef_types=["url"], example_values=["https"]
    )
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["www.test.xyz"]
    )
    path: str | None = OutputField(
        column_name="Path", cef_types=[], example_values=["/log"]
    )
    matchType: str | None = OutputField(
        column_name="Match Type", cef_types=[], example_values=["explicit"]
    )
    id: str | None = OutputField(
        column_name="Mimecast URL ID", cef_types=["mimecast url id"]
    )
    comment: str | None = OutputField(cef_types=[], example_values=["test comment"])
    disableLogClick: bool | None = OutputField(cef_types=[])
    disableRewrite: bool | None = OutputField(cef_types=[])
    disableUserAwareness: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    port: int | None = OutputField(cef_types=[], example_values=[-1])
    queryString: str | None = OutputField(cef_types=[])


def list_urls(
    params: ListUrlsParams, soar: SOARClient, asset: Asset
) -> list[ListUrlsOutput]:
    response = paginate(
        asset,
        MIMECAST_API_PATH_URL_GET_ALL,
        data={"meta": {"pagination": {"pageToken": None}}, "data": []},
        limit=params.max_results,
    )
    outputs = [ListUrlsOutput(**row) for row in response["data"]]
    soar.set_summary(UrlCountSummary(num_urls=len(outputs)))
    soar.set_message(f"Num urls: {len(outputs)}")
    return outputs
