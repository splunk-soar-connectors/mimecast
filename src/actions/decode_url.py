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

from ..app import Asset, DecodeUrlOutput, DecodeUrlParams, StatusSummary, app
from ..consts import MIMECAST_API_PATH_URL_DECODE, MIMECAST_SUCC_DECODE_URL
from ..helper import first_response_row, make_rest_call, parse_output


@app.action(
    render_as="table",
    description="Decodes URL that was rewritten by Mimecast for on-click protection",
    action_type="investigate",
    read_only=True,
    summary_type=StatusSummary,
)
def decode_url(
    params: DecodeUrlParams, soar: SOARClient, asset: Asset
) -> DecodeUrlOutput:
    response = make_rest_call(
        asset, MIMECAST_API_PATH_URL_DECODE, data={"data": [{"url": params.url}]}
    )
    output = parse_output(DecodeUrlOutput, first_response_row(response))
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_DECODE_URL))
    soar.set_message(f"Status: {MIMECAST_SUCC_DECODE_URL}")
    return output
