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
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import MIMECAST_API_PATH_URL_DELETE, MIMECAST_SUCC_REMOVE_URL
from ..helper import make_rest_call, response_rows
from ..models import RemovedUrlOutput, StatusSummary


class UnblocklistUrlParams(Params):
    id: str = Param(
        description="URL ID to unblock",
        column_name="Mimecast URL ID",
        primary=True,
        cef_types=["mimecast url id"],
    )


def unblocklist_url(
    params: UnblocklistUrlParams, soar: SOARClient, asset: Asset
) -> list[RemovedUrlOutput]:
    return remove_managed_url(params.id, soar, asset)


def remove_managed_url(
    url_id: str, soar: SOARClient, asset: Asset
) -> list[RemovedUrlOutput]:
    """Remove a URL from either managed list and return the rows from Mimecast."""
    response = make_rest_call(
        asset, MIMECAST_API_PATH_URL_DELETE, data={"data": [{"id": url_id}]}
    )
    rows = response.get("data")
    try:
        output = (
            []
            if rows is None
            else [RemovedUrlOutput(**row) for row in response_rows(rows)]
        )
    except ActionFailure as error:
        raise ActionFailure(
            "Mimecast acknowledged the request, but the result could not be read. "
            "Check the remote state before retrying."
        ) from error

    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_REMOVE_URL))
    soar.set_message(f"Status: {MIMECAST_SUCC_REMOVE_URL}")
    return output
