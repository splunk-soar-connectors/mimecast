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
from ..consts import MIMECAST_API_PATH_URL_DECODE, MIMECAST_SUCC_DECODE_URL
from ..helper import first_response_row, make_rest_call
from ..models import MetaOutput, MimecastOutput, StatusSummary


class DecodeUrlParams(Params):
    url: str = Param(description="URL to decode", primary=True, cef_types=["url"])


class DecodeUrlOutput(MimecastOutput):
    url: str | None = OutputField(
        column_name="Decoded URL",
        cef_types=["url"],
        example_values=["https://testxyz.com/login"],
    )
    meta: MetaOutput | None
    success: bool | None = OutputField(cef_types=[])


def decode_url(
    params: DecodeUrlParams, soar: SOARClient, asset: Asset
) -> DecodeUrlOutput:
    response = make_rest_call(
        asset, MIMECAST_API_PATH_URL_DECODE, data={"data": [{"url": params.url}]}
    )
    output = DecodeUrlOutput(**first_response_row(response))
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_DECODE_URL))
    soar.set_message(f"Status: {MIMECAST_SUCC_DECODE_URL}")
    return output
