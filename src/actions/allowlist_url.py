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

from ..app import Asset, AllowlistUrlOutput, AllowlistUrlParams, StatusSummary, app
from ..consts import MIMECAST_API_PATH_URL_CREATE, MIMECAST_SUCC_ALLOW_URL
from ..helper import first_response_row, make_rest_call, parse_output


@app.action(
    render_as="table",
    description="Adds URL to a managed URL allowlist",
    action_type="contain",
    summary_type=StatusSummary,
)
def allowlist_url(
    params: AllowlistUrlParams, soar: SOARClient, asset: Asset
) -> AllowlistUrlOutput:
    payload = {
        "data": [
            {
                "comment": params.comment,
                "url": params.url,
                "disableLogClick": not bool(params.enable_log_click),
                "disableRewrite": not bool(params.enable_rewrite),
                "disableUserAwareness": not bool(params.enable_user_awareness),
                "action": "permit",
                "matchType": params.match_type or "explicit",
            }
        ]
    }
    response = make_rest_call(asset, MIMECAST_API_PATH_URL_CREATE, data=payload)
    output = parse_output(
        AllowlistUrlOutput, first_response_row(response, mutation=True), mutation=True
    )
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_ALLOW_URL))
    soar.set_message(f"Status: {MIMECAST_SUCC_ALLOW_URL}")
    return output
