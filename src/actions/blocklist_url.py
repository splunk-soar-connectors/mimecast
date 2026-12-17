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
from ..consts import MIMECAST_API_PATH_URL_CREATE, MIMECAST_SUCC_BLOCK_URL
from ..helper import make_rest_call, parse_write_response
from ..models import MetaOutput, MimecastOutput, StatusSummary


class BlocklistUrlParams(Params):
    url: str = Param(description="URL to block", primary=True, cef_types=["url"])
    match_type: str | None = Param(
        description="Set to 'explicit' to block instances of the full URL or set to 'domain' to block any URL with the same domain",  # pragma: allowlist secret
        default="explicit",
        value_list=["explicit", "domain"],
    )
    enable_log_click: bool | None = Param(description="Check to enable click logging")
    comment: str | None = Param(description="Comment to add to the blocked URL")


class BlocklistUrlOutput(MimecastOutput):
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["testxyz.com"]
    )
    scheme: str | None = OutputField(
        column_name="Scheme", cef_types=["url"], example_values=["https"]
    )
    id: str | None = OutputField(
        column_name="Mimecast URL ID",
        cef_types=["mimecast url id"],
        example_values=[
            "wOi3MCwjYFYhZfkYlp2RMAhvN30QSmqOT7D-I9AbwllQ23F4PQVrq-tqZNR_yyCug4NQWyXLVq6ZJ-1zblgUsu_Md3O6Zi0qmGGdl6R5R5s"  # pragma: allowlist secret
        ],
    )
    path: str | None = OutputField(
        column_name="Path", cef_types=[], example_values=["/endpoint"]
    )
    matchType: str | None = OutputField(
        column_name="Match Type", cef_types=[], example_values=["explicit"]
    )
    action: str | None = OutputField(cef_types=[], example_values=["block"])
    comment: str | None = OutputField(
        cef_types=[], example_values=["Blocking explicit match of URL"]
    )
    disableLogClick: bool | None = OutputField(cef_types=[])
    disableRewrite: bool | None = OutputField(cef_types=[])
    disableUserAwareness: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    port: int | None = OutputField(cef_types=[], example_values=[-1])
    queryString: str | None = OutputField(cef_types=[])


def blocklist_url(
    params: BlocklistUrlParams, soar: SOARClient, asset: Asset
) -> BlocklistUrlOutput:
    payload = {
        "data": [
            {
                "comment": params.comment,
                "url": params.url,
                "disableLogClick": not bool(params.enable_log_click),
                "action": "block",
                "matchType": params.match_type or "explicit",
            }
        ]
    }
    response = make_rest_call(asset, MIMECAST_API_PATH_URL_CREATE, data=payload)
    output = parse_write_response(BlocklistUrlOutput, response)
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_BLOCK_URL))
    soar.set_message(f"Status: {MIMECAST_SUCC_BLOCK_URL}")
    return output
